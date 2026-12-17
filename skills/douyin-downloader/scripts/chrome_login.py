"""Reuse an explicitly selected dedicated browser profile for Douyin downloads."""

import os
from pathlib import Path
from urllib.parse import urlsplit

BROWSER_PATHS = {
    "chrome": (
        Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ["LOCALAPPDATA"]) / "Google/Chrome/Application/chrome.exe",
    ),
    "msedge": (
        Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Edge/Application/msedge.exe",
    ),
}
CHROME = next((path for path in BROWSER_PATHS["chrome"] if path.is_file()), BROWSER_PATHS["chrome"][0])
PROFILE = Path(os.environ["LOCALAPPDATA"]) / "Codex" / "DouyinDownloader" / "ChromeProfile"
DOUYIN = "https://www.douyin.com"
SESSION_NAMES = {"sessionid", "sessionid_ss"}


def login_cookie(context):
    cookies = context.cookies(DOUYIN)
    signed_in = any(
        cookie["name"] in SESSION_NAMES and len(cookie["value"]) > 10 for cookie in cookies
    )
    if signed_in:
        return "; ".join(f"{cookie['name']}={cookie['value']}" for cookie in cookies)
    return ""


def get_login_cookie(url, wait_seconds=300, *, use_dedicated_profile=False, allow_login=False, browser="chrome"):
    """Use the fixed downloader profile only when the user chooses it."""
    if not use_dedicated_profile:
        raise RuntimeError("请先通过浏览器连接复用用户常用 Chrome 中的抖音登录态。")
    if urlsplit(url).hostname != "www.douyin.com" or urlsplit(url).scheme != "https":
        raise ValueError("登录窗口只打开抖音 HTTPS 页面")
    if browser not in BROWSER_PATHS:
        raise ValueError("专用浏览器只能选 chrome 或 msedge。")
    executable = CHROME if browser == "chrome" else next(
        (path for path in BROWSER_PATHS[browser] if path.is_file()), None
    )
    if executable is None or not executable.is_file():
        raise RuntimeError(f"指定的专用浏览器 {browser} 不可用，请恢复其入口。")
    profile = PROFILE if browser == "chrome" else PROFILE.parent / "EdgeProfile"
    if not allow_login and not profile.is_dir():
        raise RuntimeError(f"下载专用 {browser} 档案尚未建立。")

    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            str(profile), executable_path=str(executable), headless=False
        )
        try:
            cookie = login_cookie(context)
            if cookie:
                print("已复用专用浏览器档案中的抖音登录态。", flush=True)
                return cookie
            if not allow_login:
                raise RuntimeError("下载专用浏览器档案没有可复用的抖音登录态。")
            page = context.pages[0] if context.pages else context.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=25000)
            print("专用浏览器窗口等待登录。扫码完成后会保留本机档案。", flush=True)
            for _ in range(wait_seconds // 2):
                page.wait_for_timeout(2000)
                cookie = login_cookie(context)
                if cookie:
                    print("检测到抖音登录，正在保存专用浏览器档案。", flush=True)
                    return cookie
            raise TimeoutError("独立窗口等待扫码超时")
        finally:
            context.close()
