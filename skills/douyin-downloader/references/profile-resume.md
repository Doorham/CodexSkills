# 作者主页翻页与续传

1. 解析主页短链，核对目标作者、`sec_uid`、输出目录和已有下载清单。接续时先读取已保存的作品 ID 与文件对应关系。新任务输出位置按 [保存位置](../SKILL.md#保存位置) 确定。
2. 通过可用浏览器连接接管用户常用 Chrome 中的作者主页。优先复用已有标签页，否则在同一 Chrome 档案打开主页标签页。登录状态以抖音页面显示和实际翻页为准。连接超时、无法确认网址或读取失败时，保留进度并报告对应故障。浏览器连接失败不能触发扫码或切换档案。
3. 在主页的作品区翻页或滚动，分批收集已加载的公开作品链接、作品 ID 和类型，保留已收集的 ID。以页面明确显示已到底，或作品列表数量与可核实的主页计数一致，确认列表取全。单次滚动没有新增、列表为空或公开接口只返回首批时，保留为未完成。对署名差异核对本人、共创或主页收录关系，继续处理其余作品。可从作品链接解析视频，或复用抖音返回的媒体地址。
4. 用作品 ID 去重，已有成功记录且对应文件仍在时跳过。只下载视频，按实际列表区分图文。复用本 Skill 的 `save_video` 或等效校验，从抖音 CDN 下载并用 `ffprobe` 检查视频轨、时长和尺寸，校验通过后才归位。逐条记录作品 ID、实际文件名及结果，失败项可继续补。
5. 报告翻页是否到末页、视频保存和失败数，以及主页计数与列表实取数的差异。更改会话处理后，用同一 Chrome 档案重新接续翻页，确认现有登录和下载进度都能复用。

## 通过远程调试接续常用 Chrome

Chrome 144 及更新版本支持对正在运行的浏览器授权调试。扩展接管超时时，用户可在常用 Chrome 的 `chrome://inspect/#remote-debugging` 启用调试，并亲自在 Chrome 弹窗中允许连接。通过 [Chrome 官方连接方式](https://developer.chrome.com/docs/devtools/agents/use-cases/auto-connect) 接入，或使用 Playwright 的 `connect_over_cdp` 连接 Chrome 已发布的本机调试端点。Windows 可从 Chrome 数据目录的 `DevToolsActivePort` 读取端口和 WebSocket 路径，只连接本机地址。保留原 Chrome 档案和登录状态，连接结束后只断开工具连接。

接管已打开的指定作者主页，监听该标签内匹配作者 `sec_user_id` 的抖音作品列表响应。滚动作品列表触发后续请求，以有效的 `has_more=0` 确认已到末页。页脚推荐和其他非作品区链接不能计入作者列表。记录作品 ID 和媒体数据供续传，登录态由原 Chrome 会话处理。

## 用户明确选用下载专用档案时

[chrome_login.py](../scripts/chrome_login.py) 是可选入口，需要选定的浏览器和 Python Playwright。仅在用户明确选用固定的下载专用档案时调用 `get_login_cookie(profile_url, use_dedicated_profile=True)`，档案位于 `%LOCALAPPDATA%/Codex/DouyinDownloader/ChromeProfile`。已有登录时复用同一档案。用户明确选用 Edge 专用档案时传 `browser="msedge"`，使用同一父目录下的 `EdgeProfile`。Chrome 专用档案沿用 `ChromeProfile`，启动或连接故障先修复原入口。用户另外明确要求扫码时才传 `allow_login=True`。登录由 Chrome 保存在本机，脚本内存中的登录值仅用于抖音官方接口，子进程用标准输入接收。

本机用登录态请求抖音作者作品接口 `https://www.douyin.com/aweme/v1/web/aweme/post/`。上次先试 F2 的 `DouyinCrawler.fetch_user_post`，遇到空页或无效结果后，切到 [DTK 本地源码](https://github.com/Evil0ctal/Douyin_TikTok_Download_API) 的 `author_posts_params`、`NativeSigner` 和本机 HTTP 客户端直连，实际由这条备用路线翻到末页。按返回的 `max_cursor` 继续。分页状态兼容布尔值与整数 0／1，仅在有效响应明确结束分页时记为翻完。重复游标和异常空页须保留为未完成。对单条署名差异单独核对本人、共创或主页收录关系，继续处理同页其余作品。已实测共创可通过 `cooperation_info.co_creators[].sec_uid` 确认，主发布者可能是其他账号。

## 本机历史实测

旧版直连流程在「查找抖音视频下载 Agent 库」对话跑通。独立 Chrome 扫码后，本机脚本翻完三个作者的列表，补下 256 条视频，累计校验 365 条 MP4。

