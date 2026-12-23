"""Save a single public Douyin video on Windows."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import getproxies, proxy_bypass


DOUYIN = "https://www.douyin.com"
DEMO = "https://demo.douyin.wtf"
MOBILE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
)
CDN_SUFFIXES = (".douyin.com", ".iesdouyin.com", ".douyinvod.com", ".zjcdn.com",
                ".douyinstatic.com", ".bytecdn.cn", ".snssdk.com")


class DownloadError(Exception):
    pass


class TransportError(DownloadError):
    pass


HTTP_WORKER = Path(__file__).with_name("http_transport.py")


def run_http(spec, route, timeout, output):
    spec = {**spec, "route": route, "read_timeout": timeout}
    if output is not None:
        output.unlink(missing_ok=True)
    # A media response creates the part file only after its headers arrive.
    # Limit that initial wait while allowing the rest of the transfer to finish.
    initial_timeout = min(8, timeout) if output is not None else timeout
    with subprocess.Popen([sys.executable, str(HTTP_WORKER)], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        try:
            try:
                stdout, _ = process.communicate(json.dumps(spec).encode("utf-8"), timeout=initial_timeout)
            except subprocess.TimeoutExpired:
                if output is None or not output.exists() or initial_timeout == timeout:
                    raise
                stdout, _ = process.communicate(timeout=timeout - initial_timeout)
        except subprocess.TimeoutExpired as exc:
            process.kill()
            process.communicate()
            raise TransportError("HTTP 请求超过时限，已终止网络进程") from exc
    try:
        response = json.loads(stdout)
    except (ValueError, UnicodeError) as exc:
        raise DownloadError("HTTP 客户端未返回有效结果，请核对 requests 依赖") from exc
    if response.get("error"):
        error = TransportError if response.get("retry_route") else DownloadError
        raise error(response["error"])
    if response["status"] in (502, 503, 504):
        raise TransportError(f"HTTP {response['status']}")
    if response["status"] >= 400:
        raise DownloadError(f"HTTP {response['status']}")
    return response


def http_request(url, *, method="GET", headers=None, payload=None, output=None, timeout=18,
                 follow_redirects=True, read_body=True, cookie_jar=None):
    spec = {"url": url, "method": "POST" if payload is not None else method,
            "headers": headers or {}, "payload": payload,
            "output": str(output) if output is not None else None,
            "follow_redirects": follow_redirects, "read_body": read_body,
            "cookie_jar": str(cookie_jar) if cookie_jar is not None else None}
    try:
        return run_http(spec, "system", timeout, output)
    except TransportError as exc:
        proxies = getproxies()
        if spec["method"] not in ("HEAD", "GET") or not (proxies.get("https") or proxies.get("all")):
            raise
        alternate = "proxy" if proxy_bypass(urlsplit(url).hostname) else "direct"
        label = "已有 HTTPS 代理" if alternate == "proxy" else "直连"
        print(f"系统网络路径失败（{exc}），尝试{label}。", file=sys.stderr, flush=True)
        return run_http(spec, alternate, timeout, output)


def short_link_target(url):
    failures = []
    for method in ("HEAD", "GET"):
        try:
            response = http_request(url, method=method, headers={"User-Agent": MOBILE_UA},
                                    follow_redirects=False, read_body=False, timeout=8)
            location = response.get("location")
            if 300 <= response["status"] < 400 and location:
                return urljoin(url, location)
            failures.append(f"{method}: HTTP {response['status']}，未返回跳转地址")
        except DownloadError as exc:
            failures.append(f"{method}: {exc}")
    raise DownloadError(f"抖音短链解析失败（{'；'.join(failures)}）。")


def video_id(share_text):
    match = re.search(
        r"https?://(?:v|www)\.douyin\.com/[^\s<>\"，。；！？、…]+"
        r"|https?://www\.iesdouyin\.com/[^\s<>\"，。；！？、…]+",
        share_text.replace(r"\://", "://"), re.I,
    )
    if not match:
        raise DownloadError("未找到抖音作品链接。")
    url = urlsplit(match[0])
    if url.hostname == "v.douyin.com":
        url = urlsplit(short_link_target(url._replace(scheme="https", query="", fragment="").geturl()))
    if url.hostname not in {"www.iesdouyin.com", "www.douyin.com"}:
        raise DownloadError("短链未跳转到可识别的抖音作品页。")
    if url.hostname == "www.douyin.com" and url.path.rstrip("/") in {"", "/jingxuan", "/discover"}:
        raise DownloadError("本次短链跳转未取得作品地址，请核对该链接在浏览器中的实际跳转结果。")
    match = re.fullmatch(r"/(?:share/)?video/(\d{16,22})/?", url.path)
    if match:
        return match[1]
    modal_id = parse_qs(url.query).get("modal_id", [""])[0]
    if url.hostname == "www.douyin.com" and re.fullmatch(r"\d{16,22}", modal_id):
        return modal_id
    raise DownloadError("此链接未指向可识别的单条抖音视频。")


def share_page(content_id):
    url = f"https://www.iesdouyin.com/share/video/{content_id}/"
    page = http_request(url, headers={"User-Agent": MOBILE_UA})["body"]
    match = re.search(r"window\._ROUTER_DATA\s*=\s*", page)
    if not match:
        raise DownloadError("分享页没有作品数据")
    try:
        router, _ = json.JSONDecoder().raw_decode(page[match.end():])
        item = router["loaderData"]["video_(id)/page"]["videoInfoRes"]["item_list"][0]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise DownloadError("分享页没有可用的视频地址") from exc
    return douyin_media(item, content_id, "douyin-share-page")


def douyin_media(item, content_id, resolver):
    if not isinstance(item, dict) or str(item.get("aweme_id", "")) != content_id:
        raise DownloadError("抖音未返回与链接对应的作品")
    video = item.get("video") or {}
    urls = (video.get("play_addr") or {}).get("url_list")
    if not urls:
        raise DownloadError("作品没有可用的视频地址")
    return {
        "title": item.get("desc"),
        "author": (item.get("author") or {}).get("nickname"),
        "duration_ms": video.get("duration"),
        "urls": urls,
        "size_bytes": None,
        "resolver": resolver,
    }


# These channels use temporary, signed-out contexts for a single public work.
BROWSER_CHANNELS = ("msedge", "chrome", None)
PLAYWRIGHT_HINT = "浏览器解析需要 Playwright，请用运行本脚本的 Python 安装 playwright。"
PAGE_URLS = ("{base}/video/{content_id}", "{base}/discover?modal_id={content_id}")


def browser_media(content_id, headless=True):
    """Try each installed browser until the requested work's media is resolved."""
    try:
        from playwright.sync_api import Error, TimeoutError, sync_playwright
    except ImportError as exc:
        raise DownloadError(PLAYWRIGHT_HINT) from exc

    def is_video_detail(response):
        url = urlsplit(response.url)
        return (response.ok and url.scheme == "https"
                and url.hostname in {"www.douyin.com", "www-hj.douyin.com"}
                and url.path == "/aweme/v1/web/aweme/detail/"
                and parse_qs(url.query).get("aweme_id") == [content_id])

    def probe(page, resolver):
        media = None

        def on_detail(response):
            nonlocal media
            if not is_video_detail(response):
                return
            try:
                payload = response.json()
                if isinstance(payload, dict) and payload.get("status_code") == 0:
                    media = douyin_media(payload.get("aweme_detail"), content_id, resolver)
            except (Error, ValueError, TypeError, DownloadError):
                # A later response or another browser may contain usable work data.
                return

        page.on("response", on_detail)
        for template in PAGE_URLS:
            if media is not None:
                break
            try:
                page.goto(template.format(base=DOUYIN, content_id=content_id),
                          wait_until="domcontentloaded", timeout=25_000)
            except TimeoutError:
                pass
            wait_seconds = 12 if headless else 120
            for _ in range(wait_seconds):
                if media is not None:
                    break
                page.wait_for_timeout(1000)
        return media

    failures = []
    started = False
    try:
        with sync_playwright() as pw:
            for channel in BROWSER_CHANNELS:
                label = channel or "bundled-chromium"
                browser = None
                try:
                    options = {"headless": headless, "timeout": 20_000}
                    if channel is not None:
                        options["channel"] = channel
                    browser = pw.chromium.launch(**options)
                    started = True
                    context = browser.new_context(locale="zh-CN",
                                                  viewport={"width": 1440, "height": 900})
                    page = context.new_page()
                    media = probe(page, f"douyin-{label}")
                    if media is not None:
                        return media
                    failures.append(f"{label}: 未取得对应作品的可用数据")
                except Error as exc:
                    failures.append(f"{label}: {type(exc).__name__}")
                finally:
                    if browser is not None:
                        try:
                            browser.close()
                        except Error:
                            pass
    except Error as exc:
        raise DownloadError(f"本机浏览器解析环境失败（{type(exc).__name__}）") from exc
    reason = "浏览器解析未取得对应作品数据" if started else "找不到可启动的浏览器"
    raise DownloadError(f"{reason}（{'；'.join(failures)}）。请核对网络、页面和验证状态。")


def demo_api(content_id, cookie_jar):
    def api(path, payload=None):
        response = http_request(f"{DEMO}/api/v1{path}", cookie_jar=cookie_jar, payload=payload, timeout=35)
        data = json.loads(response["body"])
        if not data.get("success"):
            error = data.get("error") or {}
            code = error.get("code") or "unknown"
            raise DownloadError(f"DTK 演示接口返回 {code}")
        return data["data"]

    try:
        credentials = api("/auth/demo")
        if not credentials.get("enabled"):
            raise DownloadError("DTK 演示账号当前不可用")
        api("/auth/login", payload={key: credentials[key] for key in ("username", "password")})
        data = api("/parse?wait=25", payload={"url": f"{DOUYIN}/video/{content_id}"})
        if str(data.get("content_id", "")) != content_id:
            raise DownloadError("演示接口未返回与链接对应的作品")
        if data.get("is_private") or data.get("is_deleted"):
            raise DownloadError("作品当前不公开或不可用")
        video = data["media"]["video"]
        return {
            "title": data.get("title"),
            "author": (data.get("author") or {}).get("nickname"),
            "duration_ms": data.get("duration_ms"),
            "urls": [video.get("url"), *(video.get("urls") or [])],
            "size_bytes": video.get("size_bytes"),
            "resolver": "dtk-demo",
        }
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise DownloadError("DTK 演示接口未返回可用的视频数据") from exc


def save_video(media, part, content_id):
    last_error = "解析结果里没有可用的抖音视频地址"
    for url in dict.fromkeys(media["urls"]):
        if not isinstance(url, str):
            continue
        link = urlsplit(url)
        if link.scheme != "https" or not (link.hostname or "").endswith(CDN_SUFFIXES):
            continue
        try:
            http_request(url, headers={"Referer": f"{DOUYIN}/video/{content_id}",
                                       "User-Agent": MOBILE_UA}, output=part, timeout=30)
            if media["size_bytes"] and part.stat().st_size != media["size_bytes"]:
                raise DownloadError("下载体积与解析结果不符")
            try:
                probe = subprocess.run(
                    ["ffprobe", "-v", "error", "-show_entries",
                     "format=duration:stream=codec_type,codec_name,width,height",
                     "-of", "json", str(part)], capture_output=True, timeout=15, check=False,
                )
            except subprocess.TimeoutExpired as exc:
                raise DownloadError("ffprobe 校验超时") from exc
            if probe.returncode:
                raise DownloadError("ffprobe 无法读取下载文件")
            info = json.loads(probe.stdout)
            streams = info.get("streams", [])
            video = next((s for s in streams if s.get("codec_type") == "video"), {})
            duration = float(info["format"]["duration"])
            if not video.get("width") or not video.get("height") or duration <= 0:
                raise DownloadError("文件没有有效的视频轨")
            result = {"duration": duration, "width": video["width"], "height": video["height"],
                      "video_codec": video.get("codec_name"),
                      "audio": any(s.get("codec_type") == "audio" for s in streams)}
            if media["duration_ms"]:
                declared_duration = media["duration_ms"] / 1000
                difference = duration - declared_duration
                if abs(difference) > 1:
                    # The public playwm endpoint may append a roughly three-second platform tail.
                    if not (link.path.rstrip("/").endswith("/playwm") and 2.5 <= difference <= 3.5):
                        raise DownloadError(f"下载时长 {duration:.2f} 秒与作品标注 {declared_duration:.2f} 秒不符")
                    result.update(declared_duration=declared_duration,
                                  duration_difference=round(difference, 3),
                                  duration_note="平台 playwm 媒体比作品标注长约三秒，保留完整下载文件")
            return result
        except (DownloadError, ValueError, KeyError) as exc:
            last_error = str(exc)
    raise DownloadError(f"视频下载或校验失败（{last_error}）。")


def output_path(folder, title, content_id):
    stem = (title or "").split("#", 1)[0]
    stem = re.sub(r'[\x00-\x1f<>:"/\\|?*]', "_", stem).strip(" .")[:80].rstrip(" .")
    path = folder / f"{stem or content_id}.mp4"
    is_reserved = getattr(os.path, "isreserved", None)
    reserved = is_reserved(path) if is_reserved else path.is_reserved()
    if reserved or path.exists():
        path = folder / f"{stem or 'douyin'}-{content_id}.mp4"
    if path.exists():
        raise DownloadError(f"文件已存在：{path}")
    return path


def downloads_folder():
    """Resolve the current user's Windows Downloads known folder."""
    if os.name != "nt":
        return Path.home() / "Downloads"

    import ctypes
    from uuid import UUID

    folder_id = UUID("374de290-123f-4565-9164-39c4925e467b")
    guid = (ctypes.c_ubyte * 16).from_buffer_copy(folder_id.bytes_le)
    path = ctypes.c_wchar_p()
    result = ctypes.windll.shell32.SHGetKnownFolderPath(
        ctypes.byref(guid), 0, None, ctypes.byref(path)
    )
    try:
        if result != 0 or not path.value:
            raise DownloadError("无法读取 Windows 的「下载」目录，请指定 --output-dir。")
        return Path(path.value)
    finally:
        if path:
            ctypes.windll.ole32.CoTaskMemFree(ctypes.cast(path, ctypes.c_void_p))


def download(args):
    if not shutil.which("ffprobe"):
        raise DownloadError("找不到本机命令 ffprobe。")
    if importlib.util.find_spec("requests") is None:
        raise DownloadError("缺少 requests，请用运行本脚本的 Python 安装 requests。")
    print("正在解析作品链接。", file=sys.stderr, flush=True)
    content_id = video_id(args.share_text)
    folder = (args.output_dir if args.output_dir is not None else downloads_folder()).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".douyin-", dir=folder) as temp:
        temp = Path(temp)
        try:
            print(f"正在读取作品 {content_id} 的公开分享页。", file=sys.stderr, flush=True)
            media = share_page(content_id)
        except DownloadError as share_error:
            print(f"抖音分享页解析失败（{share_error}），改用本机浏览器。", file=sys.stderr)
            try:
                media = browser_media(content_id, headless=not getattr(args, "headed", False))
            except DownloadError as browser_error:
                detail = f"本机浏览器解析失败（{browser_error}）"
                if not args.demo:
                    raise DownloadError(f"{detail}。") from browser_error
                print(f"{detail}，尝试 DTK 演示接口。", file=sys.stderr)
                try:
                    media = demo_api(content_id, temp / "demo.cookies")
                except DownloadError as demo_error:
                    raise DownloadError(f"DTK 演示接口解析失败（{demo_error}）。") from demo_error
        path = output_path(folder, media["title"], content_id)
        part = temp / "video.mp4"
        print(f"已解析作品，正在下载及校验视频（{media['resolver']}）。", file=sys.stderr, flush=True)
        info = save_video(media, part, content_id)
        part.rename(path)  # Windows rename fails if another download has claimed the path.
    return {"path": str(path), "content_id": content_id, "author": media["author"],
            "resolver": media["resolver"], **info}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("share_text", help="抖音视频链接或完整分享文本")
    parser.add_argument("--output-dir", type=Path, help="MP4 保存目录（默认使用 Windows 的「下载」目录）")
    parser.add_argument("--demo", action="store_true", help="允许 DTK 公开演示接口作为解析备用")
    parser.add_argument("--headed", action="store_true",
                        help="浏览器以可见窗口运行，每个作品页最多等待 120 秒供人工验证")
    args = parser.parse_args()
    try:
        result = download(args)
    except (DownloadError, OSError, subprocess.TimeoutExpired) as exc:
        # TimeoutExpired contains the full command, including temporary media URLs.
        message = "本机命令运行超时。" if isinstance(exc, subprocess.TimeoutExpired) else str(exc)
        parser.exit(1, f"{message}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()

