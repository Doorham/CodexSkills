# 从状态到画面

## 触发设计

- 用加载页限定职业、专精、区域、战斗场景等。进配置能看见而实战不出现，先检查父组和子项的加载，再检查触发。管理多个触发器时把“何时激活”和“谁提供进度、图标、名称”分开设置。
- Status 输入 `function(event, ...)`，每次重新求当前布尔值。登录、重载、退出设置等可能收到无参数 STATUS。勿仅在事件参数恰好匹配时才建立初态。优先监听事件，只有确实没有事件且需要连续检查才逐帧。
- Event 输入 `function(event, ...)`，返回 true 表示本次命中。隐藏选定时或自定义取消触发。触发返回 false 时才有机会调用取消函数，取消返回 true 表示隐藏。需要刷新时先决定重置时长还是忽略重复命中。
- 事件名可用空格、逗号分隔。支持的 UNIT 事件可按 `UNIT_SPELLCAST_SUCCEEDED:player` 等过滤。仅在客户端允许时用带子事件过滤的 `CLEU:SPELL_CAST_SUCCESS`，同时确认对应分支如何取得事件参数。旧版 WA 的战斗日志示例不能直接用于无限服。
- 自定义激活 `function(t) return t[1] and not t[2] end` 用于第一项成立且第二项不成立。若触发器本身监控缺失，不要重复取反。监听 `TRIGGER:1:2` 收到 `event, updatedTriggerNumber, updatedTriggerStates`，TSU 在最前面另有 states。按 cloneId 遍历，只读来源，维护自己的状态，禁止环形监听。
- 跨显示传递已知普通值用 `WeakAuras.ScanEvents("MY_PACK_UPDATE", key, value)`。自定义名加独有前缀。接收端须已加载，不能假设同步返回或历史重放。需要恢复初态时另设可查询来源。

## TSU 状态

普通触发器适合一个结果。需要多实例、结构化自定义字段或逐项更新时选 Trigger State Updater，函数为 `function(states, event, ...)`。表里每个键对应一个克隆，单实例常用空字符串。按实际身份选稳定、可读、无冲突的键。换目标、单位令牌复用、队伍变动都要清理旧项。

| 操作 | 适用场景 |
|---|---|
| `states:Update(k, delta)` | 增量合并，省略字段会保留，刷新时显式重设旧标志 |
| `states:Replace(k, full)` | 全量更新，移除已不适用的旧字段，适合计时和静态互换 |
| `states:Get(k, field)` | 读已有字段，处理缺失和待隐藏状态 |
| `states:Remove(k)` 与 `states:RemoveAll()` | 标记隐藏，框架随后回收。不要假定当场变成 nil |

先查该版本 TSUHelpers。示例使用辅助方法返回的变更标志。手写表时设置 show、changed，最后返回 true 通知重检。隐藏用 show=false、changed=true。批处理先执行每次变更再合并布尔值，避免短路跳过后续更新。全量扫描记录 seen，仅在快照可信时撤掉不再出现的条目。增量事件只处理明确新增、修改和移除的键。

- 计时用 progressType="timed"、duration、expirationTime=GetTime()+秒数、autoHide。暂停设 paused=true 与 remaining；恢复重算绝对到期时间并撤掉暂停。静态用 progressType="static"、value、total。不要混用服务器时间与 GetTime。
- name、icon、stacks、index 等控制动态信息。自定义变量框填表表达式，例如 `{priority="number", urgent="bool", additionalProgress=1}`，再由条件使用同名状态字段。条上覆盖段可给状态 `additionalProgress={{min=2,max=5}}`，边界按进度的量纲。自定义变量声明数量与最大段数对应。
- 只在触发器里决定数据。区域可被克隆池复用，优先用条件和状态恢复外观。手动注册回调、色彩和锚点要有对应还原，避免下一实例继承。

## 环境、显示与动作

- 动作的初始化、显示、隐藏框写语句，触发器、文本、排序、动画框写匿名函数。初始化可能因配置变化重复执行，注册逻辑需幂等。显示和隐藏是边沿，刷新不保证再次显示。轮询计时器须取消，延迟回调捕获稳定标识并验证仍有效。
- `aura_env.id` 是显示名，`cloneId` 是当前克隆。`aura_env.state` 是动态信息源，`aura_env.states[n]` 在适用的显示上下文里读第 n 个触发器，不能在触发器里拿它代替 TSU 参数。共享变量按克隆分键并清理。`aura_env.config` 对应作者选项的键，布尔 false 和未配置分开处理。`aura_env.saved` 仅持久化必要且可序列化的数据，预留旧结构迁移；不要保存帧、计时器、临时单位引用或跨会话 GetTime。
- 常用替换有 `%n` 名称、`%i` 图标、`%p` 剩余或当前、`%t` 总量、`%s` 层数、`%2.p` 第二触发器进度。`%c` 调用自定义文本，多返回值用 `%c1`、`%c2`。优先原生格式化。普通自定义持续时间框返回 `duration, expirationTime` 或 `current, maximum, true`。名称、图标、层数分别在对应框返回。每帧文本只做轻量显示，避免扫描单位。
- 条件先定默认外观，再设置优先级和互斥关系，检查撤销时基线恢复。声音按出现、跨阈值或每次事件分别设计。预览 OPTIONS 不触发外部动作。需要低血量等阈值时先确定实际可计算，避免来回抖动重复播报。
- 动画分开始、主体和结束。透明度返回一个值，位移和缩放各两个，颜色四个。按目标版本签名处理起点和变化量，缩放参数为目标绝对比例。结束回到基线，避免与条件争抢同一属性。

## 动态组

组里的 aura_env.state 和 cloneId 不代表子项，改读 regionData.region.state 或按 dataIndex 查看子环境。自定义排序对比两个 regionData，当前源码插入排序在第一个应前移时返回 true。优先用内置排序。组合排序相等时返回 nil 传给下一比较器，补稳定次序。只用可比较字段，避免直接排序受限数值。

自定义增长填 `newPositions[i]`，索引对齐 activeRegions。依赖状态的排序和增长分别在 Run On 填逗号分隔的实际键，如 priority,index。依赖外部数据才考虑支持版本的通配更新。看不见的子项可能仍占位，核实是否真正取消激活。检查 0、1、奇偶数、变宽、同优先级和中间项消失。
