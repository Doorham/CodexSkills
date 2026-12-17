# 执行回传与同帧取样

常规操作与预览优先 [MCP 工具](mcp-workflow.md)，直接读取本次调用的结果和变更报告；不为每次 MCP 调用再建 v2 job。本页保留专用 JSX 的状态机制、嵌套预合成时间映射以及画面与 Puppet 属性的同帧取样。

用户直接在 AE 查看工程。以下工具服务于 Agent 的执行确认和动作分析，不生成独立网页、播放器或曲线界面，也不要求用户检查中间 JSON/CSV。只针对当前问题读取必要帧与属性，不全工程倾倒。

## 执行状态

先按 [脚本接口](script-api.md) 准备 v2 job，检查唯一的现有 AE PID。`events/` 中按序号原子发布的 JSON 是回执；忽略 `.tmp`、残缺 JSON、其他 job 的事件。`status.txt` 仅为兼容辅助。

| 状态 | 意义与下一步 |
|---|---|
| prepared / checked_only | 文件就绪或检查通过，尚未派发 |
| dispatched / awaiting_start | 已提交，未证明 AE 进入 wrapper |
| started / running | AE 已进入 wrapper / 正在执行；通过 phase、current、total 看阶段进度 |
| not_started | 短等待内无入口回执；检查 AE 忙碌/模态窗口，不能重复提交 |
| completed | payload 返回，声明的输出存在且非空；继续核对任务结果和媒体 |
| error | 工程 guard、payload、显式失败或输出检查失败；保留现场查错误 |
| dispatch_uncertain / observer_error / session_exited | 派发或观察失去确认；查已有回执，不自动重试 |

`-StatusOnly` 只读当前状态。`progress_stale` 只表示近期没有进度事件，不证明死锁。单次观察最多 60 秒；超时不取消 AE 工作。执行器用每个 AE 会话的独占锁阻止尚未解决的旧任务与新任务重叠；终态后下次派发可回收锁。不得靠删锁强行重跑。外部脚本和手工操作不受该锁约束。

新 payload 可调用：

```javascript
AEJob.progress('sample', 3, 10, 'Read frame 30');
AEJob.expectArtifact('C:/Temp/task/result.json');
AEJob.result({sample_count:10});
// 需要失败时：AEJob.fail('Reason'); 即使 payload 捕获此异常，wrapper 仍报 error。
```

旧脚本自行吞掉异常时，wrapper 不能替它发现所有失败。`expectArtifact` 只验存在和非空，不能证明内容正确、新鲜或渲染完成；使用本次任务新目录，再作内容验证。

## 可选：现有会话的文件队列

`AfterFX.exe -r` 在本机曾成功，也曾没有进入脚本。需要连续执行多个已审查任务时，可在当前 AE 会话加载一次队列，避免每个任务重新操作脚本选择框。它是本地 JSX 桥，不是 Adobe MCP；不装启动项、不改首选项、不开放网络。

```powershell
py -3 -X utf8 '<skill>/scripts/prepare_bridge.py' --jobs-root 'C:/Temp/ae-jobs-session'
# 在已运行的 AE 中仅运行生成的 bridge/bootstrap.jsx 一次，并核对 heartbeat.txt 为 ready。
& '<skill>/scripts/dispatch_existing_ae.ps1' -AeProcessId <pid> -JobDirectory '<job>' -BridgeDirectory 'C:/Temp/ae-jobs-session/bridge'
```

每次会话使用新的 ASCII jobs root。队列只读取该 root 下符合 job ID 规则的请求，执行对应 wrapper；不执行请求文件的任意内容。派发前检查心跳和任务哈希，wrapper 再核对工程路径。队列忙碌或心跳过期时停止派发。它依赖 AE 主线程，模态窗口仍可能使队列暂停。

结束本轮工作后在 bridge 目录写入 `stop.request`，确认 `heartbeat.txt` 为 `stopped`；不关闭 AE。停止不会中断已经开始的 payload。`bridge-error.txt` 或 `*.bridge-error.txt` 表示桥层错误，不能冒充任务终态。不要删除旧 job、请求和 execution.claim 来重用任务。

## 画面与动作数据

`observe.py prepare` 只生成自包含取样 JSX 和 v2 job。配置精确指定 `comp_id`、`frames`、`downsample`、`tracks`，不依靠重名合成或图层名字猜测。示例 ID 必须换成当前工程实查值：

```json
{"comp_id":100,"frames":[0,5,10],"downsample":2,"tracks":[
  {"id":"body","layer_id":200,"route":[],"path":["ADBE Transform Group","ADBE Position"],"coordinate_space":"parent/native layer coordinates"}
]}
```

```powershell
py -3 -X utf8 '<skill>/scripts/observe.py' prepare --config '<task>/capture.json' --project '<current-project>.aep' --output '<new-output-folder>' --jobs-root 'C:/Temp/ae-jobs-session'
# 派发返回的 job，取得 completed 回执后：
py -3 -X utf8 '<skill>/scripts/observe.py' verify '<new-output-folder>' --wait-seconds 30
```

- `frames` 是合成相对零点的整数帧；记录 `frame * frameDuration`，显示起始时间另存，不混用。最多 600 个帧、128 条数值属性；实际按问题缩小。
- `route` 是从取样合成到属性所在合成的预合成图层 **实例 ID** 链。逐级按 time remap 求值或 startTime/stretch 换算源时间，保留映射链。`path` 支持 matchName、索引或 `{index,match_name}` 的组合，后者能检查索引是否仍对应目标。
- 每帧 PNG 与属性样本共享 frame/time；同时保存表达式、父级/素材 ID、区间关键帧及两端邻近键、插值/ease/空间切线。数值是属性原生坐标；图钉坐标不是屏幕上的脚底。enabled/in-out 标志也不代表最终可见性、实际遮挡或接触。
- 取样临时降低目标合成分辨率并在 finally 恢复时间和分辨率，不保存工程。保留 dirty 前后状态；不要为清 dirty 保存源文件。
- AE 的 PNG 写盘可能晚于脚本返回。`capture_requested` 表示已经请求输出；`verify` 在有界等待中解码实际文件，核对尺寸、帧/时间/轨道并写 CSV、SHA256 和 verification.json。不会重新渲染。缺失/损坏文件报错；显式 `--allow-partial` 只能得到 partial，不能认证完整捕获。
- 这些数据供 Agent 把“这一帧看到的动作”追溯到具体图层与属性。稀疏样本不证明帧间运动、连续播放、音频或整段表演合格；角色接触和叙事理解仍须结合实际画面。

## 已验证范围

AE 2026 / 26.0x67 的既有会话中已验证队列执行、结构化回执和同帧数值/PNG取样，包含嵌套预合成与 Puppet 位置属性。路径 guard 保留 AE 使用的映射盘符拼写，不能擅自转换成 UNC 后误判工程不同。其他版本、复杂时间重映射和异常模态的自动恢复未作全面验证。
