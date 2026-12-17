---
name: surehand-ae
description: 用 Surehand MCP 读取或编辑当前 After Effects 工程、合成、图层、关键帧和表达式，处理本地 AE Skill 安装、连接与权限。
license: MIT
metadata:
  version: "1.0.0"
---

# Working in After Effects with Surehand MCP

安装前从用户实际的 Surehand 发行方获取工具包，并显式指定 -Kit 与 -Library。已有连接时直接复用。


Use Surehand MCP for live After Effects work. Reuse the desktop session when available. Check the returned change report and the actual result. After Effects can split undo steps. Delivery, restructuring and timing tasks can each start from the user’s request.

Windows 上工具缺失或启动异常时，核对 `codex mcp get surehand-ae --json` 的启用状态、启动程序和服务文件。若只有旧版运行时路径失效，先验证已有 Surehand 专用 Node 与服务能启动，再按授权保留原值并只修该启动项。当前聊天未列工具时，可按已登记的命令和参数通过 stdio 直连同一服务。仅补 MCP 时按安装说明使用 `-McpOnly`，只处理已获授权的客户端。

## Connecting to a live project

### 桌面 AE 的识别与连接

只答疑、读资料、查安装或配置时不启动 AE。需要实测连接、读取或操作实时工程时，按以下顺序处理。用户限定只查现状、不要启动时遵守该限制。

1. **先复用。** 先用 `ae_status` 核对当前连接。已连上目标桌面版就直接用。工程不符时核对实例和目标，不自行切换工程。拒绝、暂停或 NOT RUN 时停止，不以启动新实例绕过。
2. **认桌面窗口。** 无响应时，在同一用户和桌面会话核对 AE 应用窗口（包括最小化）、启动画面、对话框、进程父级和启动时间。Dynamic Link 拉起的后台 AE、渲染引擎、残留的 AfterFX 或 CEP 进程都不能单独证明桌面版已打开。反过来，暂时没有主窗口也可能是正在启动。已打开就复用，启动中就等，有弹窗先查明阻塞，无法确认时不重复启动。
3. **确认桌面版未开，自己正常启动一次。** 按用户指定版本或本机实际安装的应用入口（如开始菜单快捷方式）启动，不带工程、强开多实例或脚本参数。等待桌面就绪和扩展注册。启动器超时先复查新进程、窗口和心跳；有启动进展就继续等，不再发启动命令。
4. **发现当前桥接。** 优先让 Surehand 自动选实例。必要时交叉核对 `instances` 的心跳、端口监听者和 CEP 的父进程是否属于目标桌面 AE。旧 `bridge-status`、陈旧登记、端口占用或健康响应各自都不足为据。只对已核实的实例临时指定 `SUREHAND_AE_BRIDGE_PORT` 排障，不固化端口，不停其他服务，不强关或重启 AE。
5. **从正常入口验证。** 就绪后用默认连接调用 `ae_status`，核对返回的 AE 版本、桌面实例（排除 `isRenderEngine: true`）、工程完整路径或未命名状态、活动项及可见的权限信息。未返回的权限不推断。区分服务已配置、能列工具、当前聊天已加载与 AE 实际响应；直连或临时指定端口的结果按实际入口报告。空工程可证明连接，不能当作已找到目标工程。

只测连接到此为止，不建对象、不渲染、不保存、不切工程。就绪后仍失败，检查“窗口 → 扩展 → Surehand MCP”的加载状态和阻塞提示，说明实际卡点与必要的本人操作，不循环重试。

For project work:

- [ ] Confirm the live instance and intended project as above before operating on it.
- [ ] Read the relevant state before editing. Reuse the current inspection until the project or target changes. Check dependencies before structural edits and resolve property paths before writing.
  - ae_get_project_info: the items in the project.
  - ae_get_comp_info: a comp's settings and layers.
  - ae_get_comp_map: nested precomps, parenting and expression links.
  - ae_get_properties (or ae_find_properties): the exact property paths and match names. Never guess a path.
- [ ] Refer to comps and layers by name or id, not by whatever happens to be active.

## Editing

- Prefer the specific tools: ae_create_comp, ae_add_layer, ae_add_shape, ae_set_property, ae_set_keyframes,
  ae_set_expression, ae_apply_effect.
- Use ae_run_script only for what they don't cover. Read the resource aemcp://docs/extendscript (or call
  ae_get_scripting_guide) first, and references/extendscript-traps.md in this skill.
- Group related edits in one ae_batch for a single intended undo step. Its default atomic mode requests rollback on failure. Verify the outcome before relying on it.
- Stay within the requested operation. Inspection alone does not authorize edits, saves, opening another project or rendering. For large or risky edits, use ae_checkpoint {action: "save", label: "..."} on the authorized working copy. Restoring opens a new file. Protect unsaved work before switching.
- On-demand tools: a chat may have only the core tools loaded. ae_tools lists every tool,
  ae_tools {describe: ["name"]} gives its parameters, and ae_call {tool, args} runs one that isn't loaded.

## Verify every edit

1. Check execution first. After an error, timeout or interruption, use the operation receipt or job log to determine whether the write started and finished. Errors do not guarantee rollback. Even a failed script can leave edits. If execution is pending or unclear, pause writes and report the uncertainty.
2. Compare the affected objects with their previous and requested states. Even on success, Changes can omit nested edits, Puppet pins or easing. For nested edits, locate the owning comp, layer and property or pin. For key edits, read the affected times, values, interpolation and incoming/outgoing speed and influence as applicable. An empty report or a preview cannot establish those values. Limit the check to affected targets.
3. Check visible results when applicable:
   - ae_render_frame: one frame. region zooms in, layers isolates, background "checkerboard" shows transparency,
     compareWith gives a difference image against another time or comp.
   - ae_render_contact_sheet: motion over time.
   - ae_get_layer_bounds: positions, overlaps and safe areas in numbers.
4. Before retrying, undoing or repairing, confirm what persisted, what rolled back and what remains incomplete. If that is unclear, stop and report the gap. Follow the tool's recovery instructions, preserve intervening manual edits and resume only the missing work. Use ae_undo only for the verified latest undoable action. A preview or another edit can change it. Never count calls to undo. Read back the result of recovery.
5. Report confirmed changes and flag any unresolved items.

## Permissions and refusals

The user picks a mode in the Surehand panel: Full, Ask (each edit waits for Allow or Deny in After Effects) or
Read-only.

- A refusal, a Deny, a pause, or a call the panel lists as NOT RUN is final. Report it in one line and stop that
  action.
- Never reach the same result another way: not with another tool, ae_run_script, ae_batch or a script file.
- If the edit is needed, say which mode would allow it. Changing the mode is the user's decision.

## Handing a project off

To send the project to someone else, package and prove it with ae_handoff_package. Follow references/handoff.md in
this skill.

## Files

Tools never replace an existing file silently: ae_save_project, ae_export_frames and the outputPath of
ae_render_frame and ae_render_contact_sheet refuse when the file exists. Pass overwrite: true only when the user
wants that file replaced.
