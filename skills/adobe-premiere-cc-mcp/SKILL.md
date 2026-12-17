---
name: adobe-premiere-cc-mcp
description: 通过本机 MCP 查询 Premiere Pro 当前打开的工程、未保存状态或时间线，操作序列、导入媒体与 AE 合成、调轨道和效果、导出，或在换机时接入服务。
metadata:
  version: "1.0.1"
---

# Premiere Pro MCP

只问操作方法时直接说明。只读磁盘上已保存的 `.prproj` 或比较文件版本时，用可用的离线读取方式（如 `read-premiere-project-fast`），不为此安装服务、调用 ping 或启动 Premiere。离线无法读取时说明具体缺口。若关心正在编辑的序列或未保存变化，必须查实时工程，不能用磁盘快照代答。


调用 ping 确认宿主版本、当前工程和序列。具备按需启动功能的本机服务会在 Premiere 未运行时启动它并等待扩展就绪。connected 为真且工程为空表示已连到欢迎页。任务已明确工程时，用 run_script 调用 app.openDocument 打开指定的 .prproj，读回工程绝对路径和序列，再用 get_timeline 读取目标时间线。已有其他工程时保留其编辑，不自动关闭或替换。

旧服务若仍报 No response from the MCP Bridge panel，先检查本机 $env:LOCALAPPDATA/pr-remix-tools/adobe-premiere-cc-mcp/scripts/Ensure-Premiere.ps1。存在时用 Windows PowerShell -NoProfile -NonInteractive -File 调用它，缺少时按正常桌面环境启动未运行的 Premiere。若正在启动，在约 50 秒内仅重试只读 ping，连通即停止。已运行仍未响应时先检查阻塞对话框和窗口 > 扩展 > Premiere MCP Link。不得强关用户进程或自动重放超时的写操作。

按工具实际 schema 使用业务工具。需要操作未直接封装的 Premiere 对象时使用 run_script，先按工程路径与序列名定位，再读写轨道和组件。导入 AE 合成可用 app.project.importAEComps，以合成名、源 AEP 路径及在线状态核对。导出用 export_sequence，传目标文件和对应预设，核对落盘文件与请求的尺寸、帧率、帧数和音轨。替换或关闭工程前保留用户编辑。

## PR MCP 初排交付

有分镜时，每个场序的第一帧对齐对应视频段的第一帧，最终剪点由用户决定。直接操作指定原序列，先读实时分镜、用户手摆示例、轨道和素材入出点。保留分镜、音轨及范围外手调内容，不另建替代序列。

1. 按场序列出序列起始帧、源文件、对应段源首帧。单镜取原片首帧，多镜按实际切镜定位每段首帧。两条片交叉使用时可按 A前、B前、A后、B后 分别摆放。已有手调入点沿用。场序以分镜内容为准，避免把每次字幕或机位说明换卡都当成切镜。
2. 按原速放入，固定后续场序起点。保留完整源媒体和可回拉余量。沿用用户示范的轨道和可见边界，余量需完整留在时间线上时可分轨错层，让下一场从首帧可见。不得擅自选表演剪点、变速、定格或推移后镜来填满占位。明确要求整条原片顺排时按该次要求执行。
3. 按序列帧率回读每段起点、源入点、速度和上层遮挡，核对场序首帧与对应画面是否同帧，报告具体偏差。先核清跨段复用和实际可用帧数，再判断缺口，不能由空隙直接推断需要补生。

常用操作见[上游示例](references/recipes.md)，受托调色时参阅[调色说明](references/grading.md)。按当前任务选用。
