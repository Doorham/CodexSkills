# 07 · 曲风配方

> 范围说明：以下具体编曲是可选设计。选用某一设计后检查它是否实现；未选用时不得自动加入。预设不是所有歌曲的统一结构。
> 这些是依社区写法整理的原创曲风示范，未做本轮音频实测，证据为 working-hypothesis。参考 [提示词模块](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/references/prompt-patterns.md)与[标签指南](https://github.com/eas4ai/suno_ai_meta_tags_guide)。按用户内容选择声音与结构，不整套照搬。模型依可用性选择，忠于 Style 时建议 Variety=0。
>
> **Style 与 Exclude 分别复制。** 排除项只保留本次实际不要的声音；示例的数目不是平台限制。以下人声、结构和风险提示均是可选择的创作建议，不是当前版本的成功率或强制要求。

## 1. 华语抒情 / Mandopop Ballad

**Style**

```text
Mandopop ballad, 72 BPM, key of C major, felt piano intro, warm cello,
soft brushed drums entering before the chorus, intimate female mid-alto,
natural Mandarin diction, restrained verse, open-vowel chorus,
warm analog production, emotional, restrained, understated dynamics.
```

**Exclude**

```text
EDM drop, rap, over-compressed pop sheen
```

- 人声：`clear Mandarin, conversational verse, controlled belt in chorus`
- 结构：Intro / Verse / Pre / Chorus / Verse 2 / Chorus / Bridge / Final Chorus / Outro
- 试听对照：按实际速度检查字密度和末字清晰度，句长可变；没有旋律不判断倒字已解决。

## 2. 粤语 / City Pop

**Style**

```text
Cantopop city pop, 104 BPM, slap bass, clean chorus guitar, Rhodes chords,
tight 80s drums, female lead with clear Cantonese diction,
smooth and slightly detached delivery, glossy analog production.
```

**Exclude**

```text
EDM, heavy distortion, Mandarin phrasing
```

- 人声：`Cantonese, stable ending particles, soft attack`
- 结构：Intro / Verse / Pre / Chorus / Verse 2 / Chorus / Sax Solo / Final Chorus
- 试听对照：检查自然粤语语序、句尾助词与实际字音，不用字数证明可唱性。

## 3. 独立流行 / Bedroom Pop

**Style**

```text
Intimate indie pop, 92 BPM, clean electric arpeggio, soft synth pad,
rounded sub-bass, laid-back drums, breathy female mid-alto,
close-miked vocal with short reverb, narrow bedroom production.
```

**Exclude**

```text
stadium drums, EDM drop, over-compression
```

- 人声：`conversational, slightly shy, doubled only in chorus`
- 结构：Intro / Verse / Chorus / Verse / Chorus / Bridge / Outro
- 试听对照：是否需要房间声、滑弦或呼吸由本次质感决定；干净制作不等于错误。

## 4. 摇滚 / Alt Rock Anthem

**Style**

```text
90s alternative rock anthem, 128 BPM, cranked tube amps, palm-muted
power chords, driving live drums, melodic bass, gritty male lead,
raw shouted chorus harmonies, dry room production, wide guitars.
```

**Exclude**

```text
pop sheen, EDM, crowd noise
```

- 人声：`raspy, strained but melodic, dry unprocessed voice`
- 结构：Short Intro / Verse / Chorus / Verse / Chorus / Guitar Solo / Bridge / Final Chorus
- 试听对照：若实际出现不需要的观众声，比较 studio performance 与对应 Exclude 的单项改动。

## 5. 说唱 / Trap

**Style**

```text
Modern trap, 150 BPM, dark minor key, short consistent 808s with clear kick
separation, rolling hats, minimal loop, dry upfront male rap,
deadpan spoken cadence, strictly rhythmic flow, sparse ad-libs, tight low end.
```

**Exclude**

```text
melodic chorus, EDM drop, live drums
```

- 人声：`deep male rap, tight flow, aggressive but controlled`
- 结构：Intro / Verse / Hook / Verse / Hook / Bridge / Verse / Hook
- 试听对照：检查自然重音和呼吸，按节奏调整句长；标点与连字符不保证改变 flow。

## 6. 电子 / EDM

**Style**

```text
Melodic house, 124 BPM, four-on-the-floor, sidechained pad, plucked synth
hook, tight clap, deep sub-bass, female vocal chop, wide stereo,
festival-sized, euphoric, controlled energy.
```

**Exclude**

```text
live drums, acoustic guitar, rap
```

- 人声：`short vocal chops, airy, repetitive`
- 结构：Intro / Build / Drop / Breakdown / Build / Drop / Outro
- 试听对照：若段落事件缺失，给 Build 或 Drop 一个清楚的节奏或配器 cue，再比较是否落实。

## 7. R&B / Neo-Soul

**Style**

```text
Neo-soul, 78 BPM, Rhodes chords, warm fingerstyle bass, lazy pocket drums,
subtle guitar licks, smoky female alto, layered background harmonies,
analog warmth, intimate late-night mix.
```

**Exclude**

```text
EDM, trap hats, over-quantized drums
```

- 人声：`sultry, behind the beat, melisma used sparingly`
- 结构：Intro / Verse / Pre / Chorus / Verse / Chorus / Bridge / Outro
- 试听对照：转音数量按唱法目标决定，听清晰度和措辞，不设通用数量。

## 8. 民谣 / Singer-Songwriter

**Style**

```text
Acoustic folk, 84 BPM, fingerpicked steel-string guitar, upright bass,
light shaker, close-miked male vocal, natural room, drumless arrangement,
storytelling delivery, warm and unpolished.
```

**Exclude**

```text
drums, percussion, synth
```

- 人声：`intimate, conversational, slight nasal, breath audible`
- 结构：Intro / Verse / Chorus / Verse / Chorus / Bridge / Outro
- 试听对照：若用户要无鼓，Style 可写 drumless arrangement，Exclude 只放本次不要的鼓或打击乐。

## 9. 电影感 / Orchestral

**Style**

```text
Cinematic orchestral, 68 BPM, solo piano motif, warm strings, low brass,
timpani hits, wordless female choir, wide hall reverb,
slow build from intimate to massive.
```

**Exclude**

```text
drum kit, electric guitar, EDM
```

- 人声：`wordless choir only` 或 `operatic female soprano`
- 结构：Intro / Main Theme / Build / Climax / Outro
- 试听对照：用具体编制、动态与空间表达目标；不默认规模越大越好。

## 10. Lo-fi / Study

**Style**

```text
Lo-fi hip-hop, 82 BPM, dusty vinyl crackle, warm Rhodes loop, soft kick,
brushed snare, upright bass, strictly instrumental, tape saturation,
rainy window ambience.
```

**Exclude**

```text
EDM, bright pop mix, loud drums
```

- 人声：`none` 或 `soft spoken word snippet`
- 结构：Intro / A / B / A / Outro
- 试听对照：循环是否需要变化由用途决定；背景音乐可以稳定重复，不强制逐段加乐器。

## 11. Synthwave / Retrowave

**Style**

```text
Synthwave, 110 BPM, gated reverb drums, analog arpeggio, wide saw pads,
octave bass, glassy lead, nostalgic 1980s production, neon night drive.
```

**Exclude**

```text
modern pop drop, acoustic instruments, rap
```

- 人声：`breathy female lead` 或纯器乐
- 结构：Intro / Verse / Chorus / Instrumental / Verse / Chorus / Outro
- 试听对照：明确具体的合成器、鼓与空间目标；听是否出现不需要的年代联想，再局部调整。

## 12. Hyperpop

**Style**

```text
Hyperpop, 160 BPM, pitched-up vocals, glitched synth leads, distorted 808s,
bright supersaw chords, maximalist production, sudden drops and edits.
```

**Exclude**

```text
organic instruments, slow tempo, conservative mix
```

- 人声：`pitched-up, exaggerated, auto-tuned, shouted ad-libs`
- 结构示例：短、密、频繁切换；是否采用传统 verse/chorus 按本次内容选择。
- 试听对照：把需要的 glitch、stutter 或突变写清；是否落实须试听，不预设模型一定正常化。

## 13. 金属 / Metalcore

**Style**

```text
Melodic metalcore, 150 BPM, drop-tuned rhythm guitars, tight double-kick,
melodic lead, clean male verse vocal, screamed chorus, layered gang vocals,
wide modern metal production.
```

**Exclude**

```text
constant screaming, pop chorus, EDM
```

- 人声：`clean verse, screamed chorus, restrained screaming overall`
- 结构：Intro / Clean Verse / Screamed Chorus / Verse / Breakdown / Solo / Final Chorus
- 试听对照：对照各段的清唱与嘶吼分工，发生混淆再局部改 cue；不声称所有生成都会全程 scream。

## 14. 快速混搭公式

**Style**

```text
<主 genre> with <一个 accent 乐器/节奏> in <一个段落>,
<tempo>, <2–3 件核心乐器>, <vocal>, <production>.
```

例：

```text
Indie folk with a muted trap hi-hat in the bridge, 88 BPM,
fingerpicked guitar and upright bass, intimate female vocal, warm room.
```

**Exclude**

```text
EDM drop, live drums, distorted guitars
```

**建议**：为融合元素分配清楚角色；用户明确要复合曲风时保留该目标，不限于单一段落。
