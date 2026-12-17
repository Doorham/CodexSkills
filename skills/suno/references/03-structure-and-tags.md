# 03 · 结构、标签与编曲控制

依据：[社区标签指南](https://github.com/eas4ai/suno_ai_meta_tags_guide)及 [prompt-patterns](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/references/prompt-patterns.md)。标签是可尝试的结构提示，不是官方编排指令或成功率保证。

## 基础标签

| 标签 | 常见用途 |
|---|---|
| [Intro] | 开场 |
| [Verse] / [Verse 1] | 主段、叙事 |
| [Pre-Chorus] | 副歌前连接 |
| [Chorus] / [Hook] | 回环或记忆点 |
| [Bridge] / [Interlude] | 对比或间奏 |
| [Build] / [Drop] / [Breakdown] | 电子或重型曲风中的能量段落 |
| [Instrumental Break] / [Solo Section] | 器乐展示 |
| [Outro] / [End] | 收束 |

普通标签可直接使用；没有必要为每段指定主奏。标题也不自动生成对应音乐事件，须看实物。

## cue 怎么加

先描述目标段落的一个重要变化，例如：

```text
[Verse 1: close vocal, restrained]
[Chorus: wider drums, layered harmonies]
[Interlude: muted trumpet carries the melody]
```

这些仅是写法示范。不要同段堆叠相互矛盾的演唱方式，不把 pipe、冒号或大小写宣称为固定权重语法。全局人声可写 Style，局部演唱变化可写 cue。

## 依歌曲任务选结构

| 任务 | 可选骨架 | 不强加的内容 |
|---|---|---|
| 流行或叙事歌 | Verse → Chorus → Verse → Chorus → Outro | 不必一定有 Intro、Pre-Chorus、Bridge |
| 说唱 | Verse → Hook → Verse → Hook | Hook 可念唱或旋律化，按用户要求 |
| 舞曲 | Build → Drop → Breakdown → Drop | 不套流行歌词段落数量 |
| 环境或画面配乐 | Theme → Development → Return / Ending | 可持续、循环、渐变，不强求副歌 |
| 长篇分章 | 按情绪或主题分段，必要时 Extend | 不因长度自动要求升调或全编制高潮 |

骨架只是选择工具。慢歌不强制更高八度，强烈歌曲不强制全程爆发；升调、独奏、静默、密度变化都由内容决定。

## 标签没被落实时

1. 标出缺失事件所在段落和时间，对照 Style 是否冲突。
2. 只给该段增加一个清楚的声音或动态 cue，比较该事件是否出现。
3. 仍无效时简化冲突标签或改用局部替换，不改其他已满意段落。
4. 需要增加后续段落再用 Extend；跨段生成不能保证无缝，比较接点的节拍、人声和尾音。

空行、标点、重复标签对不同版本的影响不稳定，不把删空行作为通用修复。精确小节、转调与器乐出入仍需音频验证；文字标签本身不是完成证据。

## 纯器乐

优先开启实际界面的 Instrumental 设置。歌词可留空，用户需要控制发展时再提供简短结构标签；不要把“没有歌词也必须填满结构”写成必选条件。出现人声后，核对设置并将实际不需要的人声类型列入 Exclude。
