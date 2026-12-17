# 05 · 工作流

依据：[官方 v6 FAQ](https://help.suno.com/en/articles/13924481)、[局部替换](https://help.suno.com/en/articles/3271873)、[Extend](https://help.suno.com/en/articles/2409601)、[Cover](https://help.suno.com/en/articles/2872257)、[Remaster](https://help.suno.com/en/articles/8105281)、[Stems](https://help.suno.com/en/articles/13925185)、[社区编辑 Skill](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/references/edit-and-mashup.md)。界面步骤来自对应文章，不能证明当前账户显示完全一致。

## 先定 brief

明确用途、语言、曲风、速度感、人声或器乐、希望保留的内容、要改的内容和目标长度。已有信息沿用；完整填写表格不是开工门槛。

Simple 可用于一句创意或多素材探索；Custom 适合独立填写歌词和 Style。没有哪种模式保证可复现或精确锁定结构。

## 新歌

1. 写简短创意意图，按 `02` 分开 Style、Exclude、人声与歌词。
2. 选可用模型；想保留手写 Style 则建议 Variety=0。Max Mode 按 `01` 的适用条件与成本取舍，不机械常开。
3. 交完整复制块及评价目标。授权生成后才操作，完整听过才评价相应音频范围。
4. 比较内容、Hook、风格、人声与结构各自是否达到目标，只改一个主要变量。没有改善就复查假设，不默认无限增加候选。

## 探索到精修

社区可选路线：用 v6-wild 围绕一个问题探索，从结果中只选择有用的一个想法，带入 v6 的清晰 brief。语言、主体曲风、已定歌词和参考分工继续保留，不用探索结果覆盖所有现行要求。无需每次先跑 mini 或 wild。

## 局部改词与换段

聊天交付中，已有完整原稿就完整重贴 Style、Exclude、Lyrics；另给局部编辑指令，明确段落或时间范围、原句、新句、保留项。用户只要片段时按其范围给。缺完整原稿先读已有材料，不编造周边内容。

**供编辑入口使用的指令示范**

```text
Make a local lyric edit only.
Section: <section or timestamp>.
Original line: "<exact original line>"
Replace with: "<new line>"
Preserve the surrounding lyrics, voice, tempo, key and arrangement.
Match the existing phrasing as closely as possible.
```

保留旋律和节奏是目标，不保证生成绝对一致；新句音节差异大时说明哪些局部重分配可以接受。

官方 Replace Section 文章给出的路径：歌曲 More Actions → Edit → Replace Section，拖选片段、修改对应歌词、Recreate Section 并确认，然后比较两个候选，选定后形成新 Whole Song。该功能文章注明 Pro / Premier；以当前账号为准。回听接点、前后歌词及完整歌曲，不能只验改动句。

## Extend

适合续写、补结尾或逐段发展。按官方文章，进入歌曲 Remix/Edit → Extend，选择保留范围和续接点，填写后续歌词或风格；选到满意延伸后使用 Get Whole Song。

保留当前 BPM、调性、人声及配器的目标写清，但不宣称文字能锁死它们。先听实际接点，比较节拍、句尾、和声和人声过渡；若已有收尾导致接不上，换一个仍有音乐连续性的接点。长度与段落由本曲需要决定，不强制先做固定秒数前奏。

## 分段拼装

需要清晰器乐段或多个版本的局部素材时，可在获准的 Suno Studio 或 DAW 流程里拼接。相近 BPM、调性与配器便于衔接，但仍须实际检查节拍漂移、和声、音色和接缝，不能靠同一组文字参数宣称无缝。外部后期只是可选方案，不擅自接手用户保留的合成步骤。

## Cover 与 Remaster

| 目标 | 路线 | 比较内容 |
|---|---|---|
| 改风格、编制或人声 | Cover | 哪些旋律、结构、时序仍保留，哪些发生变化 |
| 已满意内容，想改善声音与平衡 | Remaster | 同响度下的清晰度、质感、结构和演唱变化 |
| 改一个字或一段歌词 | 局部编辑 | 改词、前后文和接点 |

Cover 官方旧文说明用于自己创建的歌曲，保留旋律、改变风格；该文含早期优惠与 Beta 描述，不将其当作当前优惠或套餐保证。Remaster 当前文章区分 Subtle、Normal、High；越高可能改变越多音乐与人声细节。保留内容优先时从 Subtle 比较，未达到目标再考虑 Normal，不能把 High 当作无代价清晰化。

## 多素材与多模态

每份来源写清文件/歌曲、片段、目标角色、保留与替换内容。已有权利说明沿用；未知且影响使用时再核对。不要把参考风格自动变成复制旋律或歌手身份。

- 音频或备忘录：指定借旋律、节奏、措辞或氛围中的哪部分，说明不继承的噪声与临时伴奏。
- 图片或视频：提取情绪、运动和叙事变化；是否需要字面音效由用途决定。
- 采样与隔离：明确时间范围、目标乐器和其他层的处理。
- Mashup：给来源分配主次，避免多个 Hook 同时主导；保留用户明确需要的多个属性，不为简化擅删。

来源不被落实时，先缩短目标范围和澄清优先级，再做局部对照；不保证模型按素材原样复刻。

## EP 或多首一致性

选定需要统一的语言、人声、制作空间与核心声音，其他结构按每首任务设计。复用参数和声音描述不等于复制全部编曲；先完成用户当次授权的最小单元，再依授权展开，不自动批量生产。

## 分轨与后期交接

官方 Get Stems 支持拆分音乐层，具体拆分模式、套餐及 credits 见 `08` 链接并看当前界面。分离结果须比较泄漏和伪影，不能当作原始多轨工程。

文本交付可说明要修的时间和声音、需要的轨道、目标与评价方式；实际 DAW、母带和发行由对应授权流程负责。不套固定 EQ、压缩或响度数值，不把总线输出的响度目标当成通用验收。
