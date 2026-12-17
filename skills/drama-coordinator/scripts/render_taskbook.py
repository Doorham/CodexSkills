"""Render structured video preproduction notes as one offline HTML document."""

import argparse
import base64
import html
import json
import re
from pathlib import Path
from urllib.parse import urlsplit


IMAGE_TYPES = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".gif": "image/gif",
}


def escape(value):
    return html.escape(str(value), quote=True)


def paragraphs(value):
    return "".join(f'<p class="lines">{escape(part)}</p>' for part in value.split("\n\n") if part.strip())


def image(key, caption, images):
    if key not in images:
        raise ValueError(f"未知图片键 {key!r}")
    alt = escape(caption)
    return (
        f'<button class="image-button" type="button" aria-label="放大 {alt}">'
        f'<img data-image="{escape(key)}" alt="{alt}" loading="lazy" decoding="async"></button>'
    )


def table(block, caption):
    headers = block["headers"]
    head = "".join(f'<th scope="col" data-label="{escape(value)}">{escape(value)}</th>' for value in headers)
    rows = []
    for row in block["rows"]:
        if len(row) != len(headers):
            raise ValueError(f"表格「{caption}」的某行与表头列数不同")
        cells = "".join(
            f'<td data-label="{escape(label)}">{escape(value)}</td>'
            for label, value in zip(headers, row)
        )
        rows.append(f"<tr>{cells}</tr>")
    return (
        f'<table aria-label="{escape(caption)}"><thead><tr>{head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table>'
    )


def source_link(value):
    if not value:
        return ""
    url = urlsplit(value)
    if "\\" in value or any(ord(char) < 32 for char in value):
        raise ValueError(f"无效素材入口 {value!r}")
    if url.scheme == "https" and url.netloc:
        return f'<a href="{escape(value)}">打开原件</a>'
    if not url.scheme and not url.netloc and url.path and not value.startswith("/"):
        return f'<a href="{escape(value)}">打开原件</a>'
    raise ValueError(f"素材入口应为相对路径或 HTTPS 地址 {value!r}")


def reference(item, images):
    number = escape(item["number"])
    label = item.get("label", item["name"])
    title = f'{number} <span>{escape(label)}</span>' if label != item["name"] else number
    preview = image(item["image"], f'{item["number"]} {label}', images) if item.get("image") else ""
    return (
        f'<li class="asset"><h4>{title}</h4>{preview}'
        f'<p class="filename">{escape(item["name"])}</p>'
        f'<p class="role">{escape(item["role"])}</p>{source_link(item.get("href"))}</li>'
    )


def render_block(block, images):
    kind = block["kind"]
    title = block.get("title", "")
    caption = block.get("caption") or title or "分镜图"
    heading = f'<h3>{escape(title)}</h3>' if title else ""
    note = f'<p class="note lines">{escape(block["note"])}</p>' if block.get("note") else ""
    if kind == "archive":
        inner = "".join(render_block(child, images) for child in block["blocks"])
        return f'<details class="archive"><summary>{escape(title or "历史版本")}</summary>{note}{inner}</details>'
    if kind == "text":
        body = paragraphs(block["text"])
    elif kind == "table":
        body = table(block, title or "表格")
    elif kind == "board":
        board_image = block.get("image")
        figure = (
            f'<figure>{image(board_image, caption, images)}'
            f'<figcaption>{escape(caption)}</figcaption></figure>'
            if board_image else ""
        )
        shot_table = table(block, title or "镜头表") if "headers" in block else ""
        layout = "board-layout paired" if figure and shot_table else "board-layout"
        body = f'<div class="{layout}">{figure}{shot_table}</div>'
    elif kind == "references":
        body = '<ol class="asset-grid">' + "".join(reference(item, images) for item in block["items"]) + "</ol>"
    elif kind == "prompt":
        if not block["text"].strip():
            raise ValueError("完整提示词正文为空")
        body = (
            '<div class="copy-bar"><button type="button" data-copy>复制完整提示词</button>'
            '<span role="status"></span></div>'
            f'<pre class="prompt" tabindex="0"><span>{escape(block["text"])}</span></pre>'
        )
    else:
        raise ValueError(f"未知任务书组件 {kind!r}")
    return f'<div class="block {kind}-block">{heading}{body}{note}</div>'


def render(data, directory):
    images = {}
    for key, name in data.get("images", {}).items():
        path = directory / name
        mime = IMAGE_TYPES.get(path.suffix.lower())
        if not mime:
            raise ValueError(f"不支持的嵌入图片格式 {path.name!r}")
        images[key] = f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"

    chapters = []
    links = []
    ids = set()
    for section in data["sections"]:
        target = section["id"]
        if not re.fullmatch(r"[a-z][a-z0-9-]*", target) or target in ids or target == "top":
            raise ValueError(f"无效或重复的章节 ID {target!r}")
        ids.add(target)
        label = escape(section.get("label", section["title"]))
        links.append(f'<a href="#{target}">{label}</a>')
        meta = f'<p class="meta">{escape(section["meta"])}</p>' if section.get("meta") else ""
        blocks = "".join(render_block(block, images) for block in section["blocks"])
        chapters.append(f'<section class="chapter" id="{target}"><h2>{escape(section["title"])}</h2>{meta}{blocks}</section>')
    if not chapters:
        raise ValueError("任务书至少需要一个章节")

    values = {
        "TITLE": escape(data["title"]),
        "SUBTITLE": f'<p class="subtitle">{escape(data["subtitle"])}</p>' if data.get("subtitle") else "",
        "INTRO": paragraphs(data.get("summary", "")),
        "NAV": "".join(links),
        "SECTIONS": "".join(chapters),
        "IMAGES": json.dumps(images, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c"),
    }
    template = '<!DOCTYPE html><html lang="zh-CN"><meta charset="UTF-8"><meta name=viewport content="width=device-width,initial-scale=1">\n<style>*{box-sizing:border-box}body{font:16px/1.7 system-ui,sans-serif;margin:auto;max-width:1120px;padding:28px;background:#f4f7fa;color:#162b41}h1{line-height:1.25}h2{font-size:1.25rem;margin-top:0}p{margin:.5em 0}a{color:#096f69}button,nav a{border:0;background:#116b60;color:white;border-radius:9px;padding:.55em 1em;cursor:pointer;font:inherit;text-decoration:none}nav{display:flex;gap:8px;flex-wrap:wrap}.asset-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(245px,100%),1fr));gap:16px;padding:0;list-style:none}section,article{padding:22px;border-radius:16px;background:white;margin:20px 0;overflow-wrap:anywhere;overflow:auto}img,video{max-width:100%;max-height:65vh;border-radius:8px}.image-button{background:none;padding:0;cursor:zoom-in}pre,.lines{white-space:pre-wrap;overflow-wrap:anywhere}pre{background:#eff5f6;padding:18px;border-radius:12px;font:inherit}table{width:100%;border-collapse:collapse}td,th{border-bottom:1px solid #dde4ec;padding:10px;text-align:left;vertical-align:top}small,.note,.meta{color:#47667b}dialog{max-width:95vw;border:0;border-radius:16px}dialog img{max-height:85vh}dialog::backdrop{background:#142235cc}button:disabled{opacity:.5}</style><title>@@TITLE@@</title><body id="top"><h1>@@TITLE@@</h1>@@SUBTITLE@@@@INTRO@@<nav>@@NAV@@</nav>@@SECTIONS@@<dialog><img alt="大图"></dialog><script>\nconst images=@@IMAGES@@,dlg=document.querySelector("dialog");\ndocument.querySelectorAll("img[data-image]").forEach(i=>{i.src=images[i.dataset.image];i.parentElement.onclick=()=>{dlg.firstElementChild.src=i.src;dlg.showModal()}});\ndlg.onclick=()=>dlg.close();\ndocument.querySelectorAll("[data-copy]").forEach(b=>b.onclick=async()=>{let t=b.parentElement.nextElementSibling;try{await navigator.clipboard.writeText(t.textContent);b.textContent="已复制"}catch{getSelection().selectAllChildren(t);b.textContent="请按 Ctrl+C"}})\n</script></body></html>'
    return re.sub(r"@@([A-Z]+)@@", lambda match: values[match[1]], template)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve() or args.output.suffix.lower() != ".html":
        parser.error("输出须使用与输入不同的 .html 文件")
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        page = render(data, args.input.parent)
        args.output.write_text(page, encoding="utf-8")
    except (OSError, TypeError, KeyError, ValueError) as error:
        parser.exit(1, f"生成任务书失败：{error}\n")


if __name__ == "__main__":
    main()
