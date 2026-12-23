"""Run one bounded HTTP transfer in a disposable process for the downloader."""
from http.cookiejar import MozillaCookieJar
import json
import os
from pathlib import Path
import sys
from urllib.parse import urljoin, urlsplit
from urllib.request import getproxies

import requests


class UnsafeRedirect(Exception):
    pass


class HttpsSession(requests.Session):
    def get_redirect_target(self, response):
        location = super().get_redirect_target(response)
        if location and urlsplit(urljoin(response.url, location)).scheme != "https":
            raise UnsafeRedirect("拒绝非 HTTPS 跳转")
        return location


def transfer(spec):
    with HttpsSession() as client:
        client.max_redirects = 4
        if spec["route"] != "system":
            client.trust_env = False
            client.verify = os.environ.get("REQUESTS_CA_BUNDLE") or os.environ.get("CURL_CA_BUNDLE") or True
        if spec["route"] == "proxy":
            proxies = getproxies()
            proxy_url = proxies.get("https") or proxies.get("all")
            if not proxy_url:
                return {"error": "当前电脑未配置 HTTPS 代理"}
            if "://" not in proxy_url:
                proxy_url = f"http://{proxy_url}"
            client.proxies["https"] = proxy_url
        if spec["cookie_jar"]:
            jar_path = Path(spec["cookie_jar"])
            client.cookies = MozillaCookieJar(str(jar_path))
            if jar_path.exists():
                client.cookies.load(ignore_discard=True, ignore_expires=True)
        with client.request(spec["method"], spec["url"], headers=spec["headers"],
                            json=spec["payload"], allow_redirects=spec["follow_redirects"],
                            stream=True, timeout=(5, spec["read_timeout"])) as response:
            result = {"status": response.status_code, "location": response.headers.get("Location")}
            if response.ok and spec["output"]:
                with Path(spec["output"]).open("wb") as target:
                    for chunk in response.iter_content(chunk_size=1024 * 1024):
                        if chunk:
                            target.write(chunk)
            elif response.ok and spec["read_body"]:
                result["body"] = response.content.decode("utf-8", errors="replace")
        if spec["cookie_jar"]:
            client.cookies.save(ignore_discard=True, ignore_expires=True)
        return result


def main():
    spec = json.load(sys.stdin.buffer)
    try:
        result = transfer(spec)
    except UnsafeRedirect as exc:
        result = {"error": str(exc)}
    except requests.TooManyRedirects:
        result = {"error": "HTTP 跳转次数超过限制"}
    except requests.RequestException as exc:
        result = {"error": f"网络请求失败（{type(exc).__name__}）", "retry_route": True}
    except OSError as exc:
        result = {"error": f"本地文件处理失败（{type(exc).__name__}）"}
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8"))


if __name__ == "__main__":
    main()
