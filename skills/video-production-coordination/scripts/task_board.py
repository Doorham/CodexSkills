"""Local viewer for generation groups recorded in a shared media project (Windows)."""
import argparse
import hashlib
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen

POWERSHELL = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".bmp", ".mp4", ".webm", ".mov", ".m4v", ".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}


def json_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def label(value):
    if (not isinstance(value, str) or not value.strip() or value != value.strip()
            or re.search(r'[<>:"/\\|?*\x00-\x1f]', value) or value.endswith(".")
            or value in {".", ".."} or value.casefold() == "trash" or re.match(r"(?i)^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)", value)):
        raise ValueError("署名或任务编号不能用作 Windows 文件名")
    return value


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def validate(group):
    for key in ("title", "summary"):
        if not isinstance(group.get(key), str) or not group[key].strip():
            raise ValueError("任务需要名称和镜头简述")
    if not isinstance(group.get("assets"), list):
        raise ValueError("任务需要计划素材列表，可为空")
    for asset in group["assets"]:
        for key in ("name", "purpose"):
            if not isinstance(asset.get(key), str) or not asset[key].strip():
                raise ValueError("每项计划素材需要短名及用途")
        if asset.get("path") is not None and not isinstance(asset["path"], str):
            raise ValueError("素材路径应为文字或 null")
    for key in ("promptFile", "settings"):
        if group.get(key) is not None and not isinstance(group[key], str):
            raise ValueError(key + " 应为文字")
    if not isinstance(group.get("ready", False), bool):
        raise ValueError("ready 应为布尔值")
    return group


def file_ref(project, raw, is_prompt=False):
    if not raw:
        return None
    source = Path(raw)
    path = (project / source).resolve()
    if not path.is_relative_to(project):
        # Cross-project references must point to explicit shared files. A shared
        # record must never expose an arbitrary private path on another computer.
        if is_prompt or not source.is_absolute() or not str(path).startswith("\\\\"):
            raise ValueError("项目外素材请使用明确的共享路径，提示词须位于本项目")
    allowed = {".md", ".txt"} if is_prompt else MEDIA
    if path.suffix.lower() not in allowed:
        raise ValueError("不支持的引用类型：" + path.name)
    return path


def file_stamp(path):
    if path:
        try:
            stat = path.stat()
            if stat.st_size > 0 and path.is_file():
                return f"{stat.st_mtime_ns}-{stat.st_size}"
        except OSError:
            pass
    return ""


class TaskIndex:
    def __init__(self, project, db):
        self.project = project
        self.folder = project / "Project" / "导演台"
        self.db = db
        self.lock = threading.Lock()
        self.checked = 0
        self.version = secrets.token_hex(8)
        with closing(sqlite3.connect(db)) as con:
            con.execute("CREATE TABLE IF NOT EXISTS groups (key TEXT PRIMARY KEY, stamp TEXT, title TEXT, summary TEXT, body TEXT)")

    def refresh(self, con):
        if time.monotonic() - self.checked < 1:
            return
        old = dict(con.execute("SELECT key, stamp FROM groups"))
        changed = False
        # Check directory listings only. Media and prompts are read on expansion.
        for directory in self.folder.iterdir():
            if not directory.is_dir() or directory.name.casefold() == "trash":
                continue
            for entry in os.scandir(directory):
                if not entry.name.lower().endswith(".json") or not entry.is_file():
                    continue
                key = directory.name + "/" + Path(entry.name).stem
                stat = entry.stat()
                stamp = f"{stat.st_mtime_ns}-{stat.st_size}"
                if old.pop(key, None) == stamp:
                    continue
                group = validate(json.loads(Path(entry.path).read_text("utf-8-sig")))
                con.execute("INSERT OR REPLACE INTO groups VALUES(?,?,?,?,?)",
                            (key, stamp, group["title"], group["summary"], json.dumps(group, ensure_ascii=False)))
                changed = True
        for key in old:
            con.execute("DELETE FROM groups WHERE key=?", (key,))
            changed = True
        con.commit()
        if changed:
            self.version = secrets.token_hex(8)
        self.checked = time.monotonic()

    def listing(self, previous):
        with self.lock, closing(sqlite3.connect(self.db)) as con:
            self.refresh(con)
            if previous == self.version:
                return {"version": self.version}
            rows = con.execute("SELECT key,title,summary FROM groups ORDER BY key COLLATE NOCASE")
            return {"version": self.version, "project": self.project.name,
                    "groups": [dict(zip(("key", "title", "summary"), row)) for row in rows]}

    def group(self, key):
        with self.lock, closing(sqlite3.connect(self.db)) as con:
            self.refresh(con)
            row = con.execute("SELECT stamp,body FROM groups WHERE key=?", (key,)).fetchone()
        if not row:
            raise ValueError("此任务组已移出当前清单")
        return row[0], json.loads(row[1])


def inspect_group(index, key):
    stamp, group = index.group(key)
    assets, paths, names = [], [], {}
    changes = [stamp]
    for pos, item in enumerate(group["assets"]):
        path = file_ref(index.project, item.get("path"))
        revision = file_stamp(path)
        changes.append(revision)
        if path:
            names.setdefault(path.name.casefold(), set()).add(path)
        mime = mimetypes.guess_type(str(path))[0] if path else None
        assets.append({"name": item["name"], "purpose": item["purpose"], "exists": bool(revision),
                       "file": path.name if revision else "", "type": (mime or "").split("/")[0],
                       "url": "media?" + urlencode({"key": key, "n": pos, "v": revision}) if revision else ""})
        paths.append(path if revision else None)
    duplicates = [name for name, items in names.items() if len(items) > 1]
    prompt = file_ref(index.project, group.get("promptFile"), True)
    prompt_stamp = file_stamp(prompt)
    changes.append(prompt_stamp)
    version = hashlib.sha256(json_bytes(changes)).hexdigest()[:20]
    settings = group.get("settings") or ""
    ready = bool(group.get("ready") and prompt_stamp and settings.strip() and all(paths) and not duplicates)
    return ({"assets": assets, "settings": settings, "ready": ready,
             "duplicates": duplicates, "version": version}, paths, prompt if prompt_stamp else None)


def run_ps(script, env=None, data=None):
    command = [str(POWERSHELL), "-NoProfile", "-NonInteractive", "-STA", "-Command",
               "$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[Text.UTF8Encoding]::new($false); " + script]
    result = subprocess.run(command, input=data, capture_output=True, env=env,
                            creationflags=subprocess.CREATE_NO_WINDOW, timeout=15)
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8", "replace").strip() or "Windows 操作失败")


def copy_files(paths):
    files = list(dict.fromkeys(str(p) for p in paths))
    run_ps("Add-Type -AssemblyName System.Windows.Forms; "
           "$files=[Collections.Specialized.StringCollection]::new(); "
           "$files.AddRange([string[]](ConvertFrom-Json ([Console]::In.ReadToEnd()))); "
           "[Windows.Forms.Clipboard]::SetFileDropList($files)", data=json.dumps(files).encode("ascii"))


class Viewer(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_data(self, data, kind="application/json; charset=utf-8", code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def media(self, path):
        if not path or not path.is_file():
            raise ValueError("素材尚未到位")
        with path.open("rb") as stream:
            size = os.fstat(stream.fileno()).st_size
            start, end = 0, size - 1
            requested = self.headers.get("Range")
            if requested:
                part = re.fullmatch(r"bytes=(\d*)-(\d*)", requested)
                if not part or not any(part.groups()):
                    return self.send_error(416)
                a, b = part.groups()
                start = int(a) if a else max(0, size - int(b))
                end = min(int(b), size - 1) if a and b else size - 1
                if start > end:
                    return self.send_error(416)
            self.send_response(206 if requested else 200)
            self.send_header("Content-Type", mimetypes.guess_type(path.name)[0] or "application/octet-stream")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("X-Content-Type-Options", "nosniff")
            if requested:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            remaining = end - start + 1
            self.send_header("Content-Length", str(remaining))
            self.end_headers()
            stream.seek(start)
            while remaining:
                chunk = stream.read(min(remaining, 128 * 1024))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    def dispatch(self, post=False):
        target = urlsplit(self.path)
        port = self.server.server_port
        prefix = "/" + self.server.token + "/"
        if self.headers.get("Host") != f"127.0.0.1:{port}" or not target.path.startswith(prefix):
            return self.send_error(404)
        if post and self.headers.get("Origin") != f"http://127.0.0.1:{port}":
            return self.send_error(403)
        route = target.path[len(prefix):]
        params = {k: v[0] for k, v in parse_qs(target.query).items()}
        index = self.server.index
        try:
            if not post and route == "":
                return self.send_data(('<!DOCTYPE html><html lang="zh-CN"><meta charset="UTF-8"><meta name=viewport content="width=device-width,initial-scale=1">\n<style>*{box-sizing:border-box}body{font:16px/1.7 system-ui,sans-serif;margin:auto;max-width:1120px;padding:28px;background:#f4f7fa;color:#162b41}h1{line-height:1.25}h2{font-size:1.25rem;margin-top:0}p{margin:.5em 0}a{color:#096f69}button,nav a{border:0;background:#116b60;color:white;border-radius:9px;padding:.55em 1em;cursor:pointer;font:inherit;text-decoration:none}nav{display:flex;gap:8px;flex-wrap:wrap}.asset-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(245px,100%),1fr));gap:16px;padding:0;list-style:none}section,article{padding:22px;border-radius:16px;background:white;margin:20px 0;overflow-wrap:anywhere;overflow:auto}img,video{max-width:100%;max-height:65vh;border-radius:8px}.image-button{background:none;padding:0;cursor:zoom-in}pre,.lines{white-space:pre-wrap;overflow-wrap:anywhere}pre{background:#eff5f6;padding:18px;border-radius:12px;font:inherit}table{width:100%;border-collapse:collapse}td,th{border-bottom:1px solid #dde4ec;padding:10px;text-align:left;vertical-align:top}small,.note,.meta{color:#47667b}dialog{max-width:95vw;border:0;border-radius:16px}dialog img{max-height:85vh}dialog::backdrop{background:#142235cc}button:disabled{opacity:.5}</style><title>视频任务</title><body><h1>视频任务</h1><nav></nav><main></main><script>\nconst main=document.querySelector("main"),nav=document.querySelector("nav");\nfunction add(p,tag,t){let e=document.createElement(tag);e.textContent=t||"";p.append(e);return e}\nlet seq=0,chosen="",ver="",rev="";\nasync function get(route,post){let r=await fetch(route,{method:post?"POST":"GET",cache:"no-store"});if(!r.ok)throw Error("读取失败，请检查素材并刷新");return r.json()}\nasync function load(key){let id=++seq,k=encodeURIComponent(key);if(key!==chosen){rev="";main.textContent="正在读取…"}chosen=key;\nlet g=await get("group?key="+k+"&v="+encodeURIComponent(rev));if(id!==seq||!g.assets)return;rev=g.version;main.textContent="";\nadd(main,"p",g.settings);let grid=add(main,"div");grid.className="asset-grid";\nfor(let a of g.assets){let el=add(grid,"article");add(el,"h2",a.name);add(el,"p",a.purpose);if(!a.exists){add(el,"strong","缺少素材");continue}\nif(["image","audio","video"].includes(a.type)){let media=add(el,a.type==="image"?"img":a.type);media.src=a.url;media.controls=true}let link=add(el,"a",a.file);link.href=a.url;link.target="_blank"}\nlet copy=add(main,"button","复制素材");copy.disabled=!g.ready;copy.onclick=async()=>{try{let r=await get("copy?key="+k+"&v="+encodeURIComponent(g.version),true);copy.textContent="已复制 "+r.count+" 项"}catch{copy.textContent="请刷新后重试"}};\nlet pre=add(main,"pre",g.prompt);let btn=add(main,"button","复制提示词");btn.disabled=!g.prompt;btn.onclick=async()=>{try{await navigator.clipboard.writeText(g.prompt);btn.textContent="已复制"}catch{getSelection().selectAllChildren(pre)}}}\nasync function refresh(){try{let g=await get("groups?v="+encodeURIComponent(ver));if(g.groups){ver=g.version;document.querySelector("h1").textContent=g.project;nav.textContent="";\nfor(let row of g.groups){let b=add(nav,"button",row.title||row.key);b.title=row.summary;b.onclick=()=>load(row.key).catch(e=>main.textContent=e.message)}\nif(!g.groups.some(r=>r.key===chosen))chosen=g.groups[0]?.key||""}\nif(chosen)await load(chosen);else main.textContent="暂无任务"}catch(e){main.textContent=e.message;rev=""}finally{setTimeout(refresh,5000)}}refresh()\n</script></body></html>').encode("utf-8"), "text/html; charset=utf-8")
            if not post and route == "health":
                return self.send_data(b'{"ok":true}')
            if not post and route == "groups":
                return self.send_data(json_bytes(index.listing(params.get("v"))))
            if not post and route == "media":
                _, group = index.group(params["key"])
                pos = int(params["n"])
                if not 0 <= pos < len(group["assets"]):
                    raise ValueError("素材不存在")
                path = file_ref(index.project, group["assets"][pos].get("path"))
                if not path or params.get("v") != file_stamp(path):
                    raise ValueError("素材已更新，请使用当前版本")
                return self.media(path)
            if (not post and route == "group") or (post and route == "copy"):
                view, paths, prompt = inspect_group(index, params["key"])
                if post:
                    if params.get("v") != view["version"]:
                        raise ValueError("任务内容已变更，请查看新版后复制")
                    missing = [asset["name"] for asset in view["assets"] if not asset["exists"]]
                    if missing:
                        raise ValueError("缺少素材：" + "、".join(missing))
                    if not paths or view["duplicates"]:
                        raise ValueError("没有素材或存在同名文件，请检查素材表")
                    copy_files(paths)
                    return self.send_data(json_bytes({"count": len(set(paths))}))
                if params.get("v") == view["version"]:
                    return self.send_data(json_bytes({"version": view["version"]}))
                view["prompt"] = prompt.read_text("utf-8-sig") if prompt else ""
                if not view["prompt"].strip():
                    view["ready"] = False
                return self.send_data(json_bytes(view))
            return self.send_error(404)
        except (OSError, ValueError, KeyError, sqlite3.Error, subprocess.SubprocessError) as exc:
            return self.send_data(json_bytes({"error": str(exc)}), code=409)

    def do_GET(self):
        try:
            self.dispatch()
        except (ConnectionError, BrokenPipeError):
            pass

    def do_POST(self):
        self.dispatch(True)


def make_link(project, author):
    link = project / "Project" / f"生成任务_{author}.lnk"
    fallback = str(Path(__file__).resolve())
    def quote(value):
        return "'" + str(value).replace("'", "''") + "'"
    launcher = ("$s=Join-Path $env:USERPROFILE '.agents/skills/video-production-coordination/scripts/task_board.py'; "
                "if(!(Test-Path -LiteralPath $s -PathType Leaf)){"
                "$s=Join-Path $env:USERPROFILE '.codex/skills/video-production-coordination/scripts/task_board.py'}; "
                f"if(!(Test-Path -LiteralPath $s -PathType Leaf)){{$s={quote(fallback)}}}; "
                f"& python $s open --project {quote(project)} --author {quote(author)}; "
                "if($LASTEXITCODE -ne 0){Add-Type -AssemblyName PresentationFramework; "
                "[void][Windows.MessageBox]::Show('请检查本机 Python 3 和共享项目路径','生成任务')}")
    # Windows Script Host truncates shortcut arguments at 1023 characters.
    args = '-NoProfile -WindowStyle Hidden -Command "' + launcher + '"'
    if len(args) > 1000:
        args = args.replace("--project " + quote(project), "--project .", 1)
    if len(args) > 1023:
        raise ValueError("快捷方式参数超过 Windows 长度限制")
    env = dict(os.environ, BOARD_LINK=str(link), BOARD_ARGS=args, BOARD_EXE=str(POWERSHELL), BOARD_CWD=str(project))
    run_ps("$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:BOARD_LINK); "
           "$s.TargetPath=$env:BOARD_EXE; $s.Arguments=$env:BOARD_ARGS; $s.WorkingDirectory=$env:BOARD_CWD; "
           "$s.Description='打开项目生成任务'; $s.WindowStyle=7; $s.Save()", env=env)
    return link


def open_board(project, author, serve_only):
    import msvcrt
    key = hashlib.sha256(str(project).casefold().encode("utf-8")).hexdigest()[:24]
    cache = Path(os.environ["LOCALAPPDATA"]) / "VideoProductionBoard" / key
    cache.mkdir(parents=True, exist_ok=True)
    state = cache / "address.txt"
    query = "?" + urlencode({"author": author})
    with (cache / "server.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            for _ in range(30):
                try:
                    url = state.read_text("ascii")
                    with urlopen(url + "health", timeout=1) as response:
                        if response.status == 200:
                            if not serve_only:
                                webbrowser.open(url + query)
                            return
                except (OSError, URLError):
                    time.sleep(.15)
            raise ValueError("本机任务页服务正在启动，请稍后重新打开")
        with ThreadingHTTPServer(("127.0.0.1", 0), Viewer) as server:
            server.token = secrets.token_urlsafe(24)
            server.index = TaskIndex(project, cache / "tasks.sqlite")
            url = f"http://127.0.0.1:{server.server_port}/{server.token}/"
            atomic_write(state, url.encode("ascii"))
            if not serve_only:
                webbrowser.open(url + query)
            server.serve_forever()


def workspace_root(value):
    if not value.strip():
        raise ValueError("--project 需要指定媒体项目根目录")
    root = Path(value).expanduser().resolve(strict=True)
    if not root.is_dir() or root.parent == root:
        raise ValueError("--project 需要指定媒体项目根目录")
    return root


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("link", "put", "open", "serve"))
    parser.add_argument("--project", required=True, help="媒体项目根目录，或标准工作区内的任意路径")
    parser.add_argument("--author", required=True)
    parser.add_argument("--id")
    parser.add_argument("--input", type=Path, help="一组任务记录 JSON")
    args = parser.parse_args()
    author = label(args.author)
    try:
        project = workspace_root(args.project)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    folder = project / "Project" / "导演台" / author
    if args.action == "put":
        task_id = label(args.id)
        if args.input is None:
            parser.error("put 需要 --id 和 --input")
        group = validate(json.loads(args.input.read_text("utf-8-sig")))
        for item in group["assets"]:
            file_ref(project, item.get("path"))
        file_ref(project, group.get("promptFile"), True)
        atomic_write(folder / (task_id + ".json"), json_bytes(group))
    elif args.action == "link":
        folder.mkdir(parents=True, exist_ok=True)
        print(make_link(project, author))
    else:
        open_board(project, author, args.action == "serve")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, sqlite3.Error) as err:
        sys.exit(str(err))
