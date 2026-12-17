# 09 · 交付预设（零样本起手）

> 范围说明：以下具体编曲是可选设计。选用某一设计后检查它是否实现；未选用时不得自动加入。预设不是所有歌曲的统一结构。
> 三套可以直接跑的完整交付：Style / Exclude / Lyrics 骨架 / 参数 / 自检。
> 依据社区写法整理的原创骨架，未做本轮音频实测，不承诺命中率。配器、速度、结构和参数都可按当前内容调整；不得只换题材而强留骨架。
> 一次只换一个预设项；改完仍然给完整的 Style、Exclude、Lyrics 三块。

## 预设 A｜国语叙事抒情（叙事 + 情绪递进）

**何时用**：用户说「写首悲伤的中文歌」「讲个故事」「副歌要好记」，没指定曲风。

**Style**

```text
Mandopop narrative ballad, 76 BPM, key of A minor, felt piano and warm cello,
acoustic guitar entering in verse 2, brushed drums entering in the chorus,
intimate female mid-alto, natural Mandarin diction, conversational verse,
open-vowel chorus, restrained arrangement opening into one wide final chorus,
warm analog production, intimate room.
```

**Exclude**

```text
EDM drop, rap, over-compressed pop sheen
```

**Lyrics 骨架**

```text
[Short Instrumental Intro: solo felt piano, one bar of room noise]

[Verse 1: close-miked, conversational, piano only]
（4 行，每行 9–12 字；第一句给一个具体物件）

[Pre-Chorus: cello enters, strings rising]
（2 行，句尾留长音）

[Chorus: open vowels, doubled vocal, brushed drums enter]
（4 行；第一行就是标题句，末行重复标题或它的变体）

[Verse 2: acoustic guitar and light bass join]
（4 行；Verse 1 那件物件再出现一次，但含义变了）

[Bridge: drums out, piano and voice only]
（2–3 行，全曲最轻处）

[Final Chorus: fuller band, controlled vocal]
（同副歌 4 行；末句从疑问改成答案）

[Outro: piano alone, fade]
（1 行；回收开头那件物件）
```

**参数**

```text
Model: v6
Variety: 0
Style Influence: 75–85（若当前界面提供）
Weirdness: 25–35（若当前界面提供）
Max Mode: 目标超过 2 分钟时考虑，按成本选择
Vocal Gender: Female（若当前界面提供）
```

**自检**：内容是否向前发展？核心句是否可记？本次选择的编曲变化是否落实？同一物件回收、减法段和更高音区都不是必选项。

## 预设 B｜中文节奏说唱

**何时用**：用户要 rap / 说唱 / 态度，或上一版被「唱」出来了。

**Style**

```text
Modern boom-bap with restrained trap percussion, 88 BPM, dark minor key, dusty drum loop,
tight sub-bass 808, sparse piano stabs, dry upfront male rap,
spoken cadence throughout, dense internal rhyme, monotone delivery,
restrained ad-libs, narrow stereo, analog tape warmth.
```

**Exclude**

```text
melodic chorus, autotune, EDM drop
```

**Lyrics 骨架**

```text
[Intro: spoken, unaccompanied]

[Verse 1: beat in, 8 bars, tight flow]
（每行 10–14 音节；句尾全部短促收住）

[Hook: half-spoken chant]
（4 行；同一句重复，靠重音变化制造推进）

[Verse 2: 8 bars, flow accelerates on the last two lines]

[Bridge: beat drops out, spoken only]

[Hook]

[Outro: one line, dry close vocal]
```

**参数**

```text
Model: v6
Variety: 0
Style Influence: 80（若当前界面提供）
Weirdness: 30（若当前界面提供）
Max Mode: Off（短歌不需要）
Vocal Gender: Male（若当前界面提供）
```

**自检**：节奏是否拥挤、字词是否清楚、Hook 的念唱或旋律角色是否符合本次要求？不要求每行等音节，不把拖长音等同于唱法失败。

## 预设 C｜纯器乐 / 氛围（无人声）

**何时用**：用户要背景音乐、画面配乐、无人声，或明确说「不要人声」。

**Style**

```text
Cinematic ambient, 62 BPM, felt piano motif, warm analog pad, tape saturation,
distant field recording of rain on glass, slow harmonic movement,
wide hall reverb, a single repeating motif with held tones beneath,
intimate opening moving into an open, unresolved ending.
```

**Exclude**

```text
vocals, drums, EDM drop
```

**Lyrics 骨架（可选）**：纯器乐优先开启 Instrumental，歌词可留空；需要引导发展时才使用下列标签。

```text
[Intro: solo piano, room tone]

[Theme A: piano motif, pad enters]

[Theme A repeat: low strings join, filter opens]

[Breakdown: pad only, tape hiss]

[Theme B: piano returns with cello counterline]

[Outro: fade on piano, rain]
```

**参数**

```text
Model: v6
Variety: 0
Style Influence: 70（若当前界面提供）
Weirdness: 40（若当前界面提供）
Max Mode: 目标超过 2 分钟时考虑，按成本选择
Instrumental: On
```

**自检**：是否无人声、发展是否适合配乐用途、尾音是否完整？动机数量、动态变化和是否分段由用途决定。

## 按当前需求起稿

保留用户明确的内容、语言、用途、风格、参考分工及允许改动项，再选择有用写法。配器、结构、速度和情绪可重新设计，不强留原骨架或强加升调。交成品时填完骨架占位符，给完整独立复制块。

数值仅为 working-hypothesis 起点，不是官方最佳参数。未核对界面时，Style Influence、Weirdness、Vocal Gender 均须注明“若提供”；不可用的控件不填写。三套预设均未获得音频效果验证。
