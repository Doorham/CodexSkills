# 可复制指令块

> **按交付范围给完整块。** 常规改歌沿用完整现稿，Style、Exclude、Lyrics 各自完整重贴，参数另列，只改指定内容。用户明确只要局部编辑指令时，单独给出可执行的局部指令。纯器乐和空排除项按[输出约定](../SKILL.md#输出约定)处理。缺少原稿时先查已有材料，不编造缺失歌词。

## 1. 新歌风格块

```text
Genre: <一个主 genre + scene>
Tempo: <BPM>, <groove>
Key: <key or omit>
Instruments: <本次核心乐器，融合元素按需求选择>
Arrangement: <本次需要的音乐发展，可平稳、循环或对比>
Vocal: <性别 / 音区 / 音色 / delivery / 和声>
Production: <干湿 / 近远 / 宽窄 / 年代质感>
Arc: <从……到……>
```

## 2. Exclude 块

```text
<仅填写本次实际不需要的声音；没有则留空>
```

少量具体项目优先，2–3 项不是平台上限，不为凑数补排除项。

## 3. 歌词结构块

```text
[Short Instrumental Intro]
[Verse 1: soft, close, sparse]
[Pre-Chorus: building, drums enter]
[Chorus: loud, open, layered harmonies]
[Verse 2: add bass and guitar]
[Chorus]
[Bridge: <按本段任务选择 cue，可省略本段>]
[Final Chorus: <本次需要的变化，不必更响或升调>]
[Outro: fade on piano]
```

## 4. 改一句

```text
只做局部歌词修改。
段落：<section>
原句："<exact line>"
改为："<new line>"
保持旋律、节奏、字数感、人称、尾韵、人声、调性、速度、配器不变。
其他歌词一律不动。
```

## 5. 换一段

```text
只替换一个段落。
目标段落：<section>
段落任务：<tension / lift / reveal / closure>
新段落：
[<Section>]
<lines>
保留：人声、制作、调性、速度、其他所有段落。
```

## 6. Extend

```text
继续这首歌，只写 <段落名>。
保留：人声音色、BPM、调性、现有配器。
本段目标：<情绪 / 编曲变化>。
新歌词：
<2–6 行>
不要：<1–2 项>
```

## 7. Cover

```text
Style: <新风格，2–4 个核心元素>
Vocal: <保留或替换>
Preserve: melody, phrasing, lyric timing, song structure.
Change: instrumentation, genre, production.
```

## 8. 人声备忘录

```text
Source rights: <沿用用户已明确的权利说明，不代用户编造声明>.
Source: <file>, timestamp <mm:ss–mm:ss>.
Target element: melody and phrase timing only.
Ignore: room noise, breathing, imperfect pitch.
Preserve: the melodic contour and syllable placement.
New target: <genre>, <language>, <instruments>, <vocal gender>.
Create original supporting material.
```

## 9. Mashup

```text
Use only sources I own or have permission to use.
Take the vocals from <A> (timestamp <mm:ss–mm:ss>).
Take the drums from <B>.
Write new lyrics about <theme>.
Target: <genre>, <BPM>, <instruments>.
Preserve: vocal melody from A, drum groove from B.
Replace: everything else with original material.
Do not use any other part of the sources.
```

## 10. 采样 / 隔离

```text
Sample the riff at <mm:ss>.
Isolate <instrument>.
Build a new beat around it: <BPM>, <genre>, <drums>.
Do not preserve the original drums, bass, or vocals.
```

## 11. 诊断提问

```text
生成结果：<描述>
我改过：<列出变量>
我想要：<目标>
请给一个有依据的优先假设、最小改动、比较目标和无改善后的下一步；没有证据时说明未知。
```
