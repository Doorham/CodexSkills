# 可复用脚本接口

常规工程查询、属性、关键帧、表达式和预览先走 [MCP 工具](mcp-workflow.md)。本页保留复杂 Puppet 操作、批量数值取样与工具未覆盖的专用脚本。`AEJob`、include 和旧 wrapper 的依赖须先确认兼容，不能把依赖旧执行器的 payload 直接交给 `ae_run_script`。

这些 helper 是新整理的通用版本。原 Cheems JSX 已在 AE 2026 中运行；helper 的离线检查不能替代首次 AE 回读。创建技能时不为测试而改用户工程。

## 准备与派发

```powershell
py -3 -X utf8 '<skill>/scripts/prepare_job.py' --script '<task>/action.jsx' --project '<project>/target.aep' --out-dir 'C:/Temp/ae-puppet-jobs'
```

准备器只写文件：为 UTF-8 JSX 生成 ASCII payload、当前工程路径 guard、独立状态文件与 manifest，不启动 AE。使用自包含 JSX 或绝对 include；相对 include 会因复制而改变路径，故拒绝。Unicode 非 BMP 字符按 UTF-16 代理对转义。输出目录须为 ASCII 路径。

先查询当前 `Get-Process -Name AfterFX`，使用实际 PID 和准备器输出的 job 路径：

```powershell
& '<skill>/scripts/dispatch_existing_ae.ps1' -AeProcessId <current-pid> -JobDirectory '<job-dir>' -CheckOnly
& '<skill>/scripts/dispatch_existing_ae.ps1' -AeProcessId <current-pid> -JobDirectory '<job-dir>' -TimeoutSeconds 30
```

`-CheckOnly` 不派发。执行器要求当前仅一个 AE 且 PID 匹配；同一 job 不重复派发，未解决的旧任务阻止下一任务。`-StatusOnly` 读取已有状态，超时不终止 AE，也不自动重试。进程检查与派发之间仍存在关闭窗口的竞态，操作期间不要另行切换/关闭 AE。

v2 使用独立 job ID、按序 JSON 回执、阶段进度和执行 claim，区分已派发、已启动、进行中、完成与错误。`completed` 只表示 payload 返回且声明的输出存在非空；仍须核对内容、媒体解码和实际表演。自行吞错的旧脚本应迁移到 `AEJob.fail`；helper 不是沙箱，仍需审查目标 JSX。

需要可靠回传、重复任务保护、现有会话队列或同帧画面/属性取样时，按需读 [执行与取样](execution-and-observation.md)。v1 历史任务保留原日志，不拿新执行器重跑。

## 关键帧写入器

通过绝对路径 `$.evalFile(new File('<skill>/scripts/keyframes.jsxinc'));` 加载，或直接把库嵌入自包含任务 JSX。调用：

```javascript
var report = AEPuppetKeys.write(prop, 60, [
  {frame:0, value:[0,0], temporal:'manual', spatial:'linear', inSpeed:0, outSpeed:120},
  {frame:15, value:[40,-10], temporal:'auto', spatial:'auto'},
  {frame:30, value:[80,0], temporal:'manual', spatial:'linear', inSpeed:120, outSpeed:0}
]);
```

这是接口示例，不是步态模板。先确定 `prop` 是目标属性，不使用例子覆盖任意当前选择。

| 字段 | 约定 |
|---|---|
| frame/value | 必填，帧可为负数或分数，值必须有限且维数正确 |
| temporal | 必填：auto、manual、linear、hold |
| spatial | 空间属性必填：auto、manual、linear；非空间属性禁止传入 |
| inSpeed/outSpeed | manual 时间模式必填，标量广播或匹配 ease 维数的数组 |
| inInfluence/outInfluence | manual 下可选，默认 33.333333%；合法范围 0.1–100 |
| tangents | manual 空间模式必填 `{in:[...],out:[...]}`，匹配 2D/3D 维数 |

时间与空间 auto 可独立组合。linear 空间模式显式使用零切线，不强迫时间线性。auto 模式不允许同时传入对应手调参数，防止自动被悄悄覆盖。空间速度是非负大小；分离的一维 X/Y 则允许有符号速度。

`validate(prop,fps,keys)` 只读并返回排序后的计划；`write(...)` 完整检查后替换该属性所有键，拒绝空列表和重复帧，写完回读 auto 标记。不是事务：AE 运行错误仍可能发生在修改后，调用方应准备备份/撤销范围，失败时报告真实状态。

只修现有几个关键帧的插值时，优先原位修改这些键，不必调用整个属性替换器；保留未选键、精调切线、roving、表达式及其他既有状态。需要重建时先记录这些信息。

支持 OneD、TwoD、ThreeD、TwoD_SPATIAL、ThreeD_SPATIAL 数值属性；不支持文本、Shape、颜色或任意自定义数据。暂不提供独立入/出插值类型混合或 Continuous Bezier 专用模式；需要这些时保留既有曲线并定向扩展，而非强行套用当前 API。
