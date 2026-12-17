# 02 · 风格提示词工艺

依据：[社区 prompt-patterns](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/references/prompt-patterns.md) 与 [标签指南](https://github.com/eas4ai/suno_ai_meta_tags_guide)。以下为社区建议和原创写法示范，不是确定性控制契约。

## 四层分工

1. 创意意图：一句话说清故事、场景或用途，以及需要的情绪关系。
2. 音乐方向：曲风、速度感、主要乐器、制作空间、必要的编曲变化。
3. 人声方向：语言、音区、音色、演唱方式、和声角色；纯器乐则明确器乐目标。
4. 素材或编辑指令：每份来源的作用，保留什么、替换什么；只在使用来源或改歌时给。

Style 不承载完整歌词，排除项另填 Exclude；局部改词指令使用对应编辑入口，不能当新歌 Style。

## 起稿公式

```text
<genre and scene>, <tempo or groove>, <core instruments>,
<vocal language and delivery>, <production space>, <necessary arrangement relation>.
```

优先写最重要的声音；主导曲风明确，融合元素有角色。2–4 件核心乐器通常便于聚焦，但复杂编制按需求写清分工。多风格并非禁止，避免让它们同时争夺主导地位。

约 40–120 词可作精简起点；这是编辑建议，不是官方词数或字符上限。保留用户要求比凑字数重要。没有具体界面证据时不报输入框字符限制。

## 描述如何变具体

| 笼统 | 更明确 | 可尝试的具体声音 |
|---|---|---|
| guitar | acoustic guitar | fingerpicked nylon-string guitar, close-miked |
| drums | brushed drums | soft brushed kit, small natural room |
| synth | analog synth | warm analog pad, slow attack, slight detune |
| sad | restrained grief | conversational delivery, numb rather than crying |
| large | chamber or orchestral scale | broad string ensemble, low brass, spacious room |
| female vocal | female mid-alto | slight rasp, close and conversational |
| fast | 140 BPM | four-on-the-floor, driving eighth-note bass |

这是具体性阶梯：增加可辨别的演奏、录制或节奏关系，不是越长越有效；按本次需要停在合适层次。

不要把“某词无用”“某词固定压倒另一词”当作已证实机制。具体表达的目的是减少歧义，实际效果仍需对照。

## 常用声音词汇

- 鼓：brushed kit、tight kick、rolling hats、hand percussion。
- 低音：upright bass、fingerstyle bass、sub-bass、distorted bass。
- 键盘：felt piano、Rhodes、Wurlitzer、analog pad、glass arpeggio。
- 吉他：fingerpicked acoustic、clean electric arpeggio、crunch rhythm、slide guitar。
- 弦管：cello ostinato、violin swell、muted trumpet、flugelhorn。
- 民族乐器：erhu、guzheng、dizi、koto、tabla、bandoneon。
- 纹理：tape hiss、vinyl crackle、field recording、room tone。
- 人声：breathy、raspy、smoky、clear、whispered、spoken、crooned、belted、growled。
- 空间：dry、close、roomy、wide stereo、short reverb、hall reverb。

这是词汇选择，不是默认全部加入的清单。环境音、合唱、噪声、失真等仅在符合需求时使用。

## Style 与 Exclude

**Style 示例**

```text
Intimate dream pop, 82 BPM, clean electric arpeggio and soft sub-bass,
brushed electronic drums in the chorus, breathy female mid-alto,
close vocal with short reverb, restrained verse and a wider synth-pad chorus.
```

**Exclude 示例**

```text
distorted guitars, aggressive EDM drop
```

[官方 Exclude 文档](https://help.suno.com/en/articles/3161921)提供独立输入入口。排除项按实际不要的声音选，无需凑满；不宣称超过三项就失效，也不把否定词反向生效解释为模型定律。Simple 模式写自然语言目标即可，不为模仿 Custom 格式强行发明字段。

## 详细与简短的选择

以下两种写法解决不同的信息分工，均是示例，不是模型机制或优劣保证。

### 短 brief：其他输入已经承载细节

已有音频参考或详细歌词 cue 时，Style 可简短，避免重复冲突：

```text
Intimate acoustic pop, gentle fingerpicked guitar, warm small-room sound,
conversational lead vocal, reflective and restrained.
```

使用前确认参考和歌词确实提供了其余必要信息，不能为缩短 Style 删除用户要求。

### 制作人 brief：纯文本需写足关系

没有声音参考，或需要解释各段分工时，可以把关键关系写得更完整：

**Style**

```text
Acoustic narrative pop, 84 BPM, fingerpicked steel-string guitar and upright bass.
Close conversational lead vocal in the verses, short doubled harmonies in the chorus.
A brushed kit supports the refrain while the guitar keeps a steady pulse.
Warm small-room production, natural dynamics, a reflective but resolved ending.
```

**Exclude**

```text
crowd noise, heavy distorted guitars
```

简短和详细取决于信息放在哪里，不能据此改变曲风、内容或参考分工。段落描述仍须与 Lyrics 一致。

## 六组 Before / After

这些是提示词写法练习，不是生成结果对照，不证明 After 必然更好。每组只展示要解释的维度；实际交付仍须给完整复制块。

### 1. 同义形容词堆叠 → 声音关系

**Before**

```text
dreamy ethereal magical floating soft gentle airy tender quiet emotional
cinematic beautiful nostalgic ambient pop
```

**After · Style**

```text
Intimate dream pop, 82 BPM, clean electric arpeggios and soft sub-bass,
brushed electronic drums in the chorus, breathy female mid-alto,
close vocal with short reverb, sparse verses and a wider synth-pad chorus.
```

**After · Exclude**

```text
distorted guitars, aggressive EDM drop
```

### 2. 多种曲风争主导 → 指定融合角色

**Before**

```text
synthwave + trap + jazz + orchestra
```

**After**

```text
Synthwave led by analog synths and a steady drum-machine groove,
with a muted brass accent in the bridge.
```

该例选择了一种主导关系；如果用户确实要四种风格，都应保留并重新分配职责，不能照此示例删掉需求。

### 3. 抽象规模与情绪 → 具体声音

**Before**

```text
epic, emotional, powerful
```

**After**

```text
Broad string ensemble, low brass answering the melody, clear timpani accents,
spacious hall, a restrained opening that develops into a fuller final passage.
```

这里只演示如何具体化规模；不要求所有歌曲采用乐团或渐强。

### 4. 人声过于笼统 → 音色、音区、唱法

**Before**

```text
female vocals
```

**After**

```text
Breathy female mid-alto, conversational verses, controlled chorus delivery,
steady straight tone with subtle doubled harmonies.
```

这是声音描述，不是特定真人身份，也不保证音色复刻。

### 5. 泛称中文歌 → 语言与制作方向

**Before**

```text
sad Chinese song, beautiful
```

**After**

```text
Mandopop ballad, 72 BPM, felt piano and cello, intimate mid-alto lead,
natural Mandarin diction, conversational verses, clear sustained chorus phrases,
warm small-room production.
```

普通话仅为本例选定语言；粤语或双语需求不得因此被替换。

### 6. 泛称说唱 → 节奏与演唱职责

**Before**

```text
rap, trap, hard
```

**After**

```text
Modern boom-bap led by tight drums, with restrained trap hi-hat accents,
dry upfront Mandarin rap, precise consonants, rhythm-led verses,
a short spoken hook and compact warm production.
```

说唱可以包含旋律；该例的 spoken hook 只服务于此例设定，不是所有 rap 的要求。

## 自检

- 主导声音及素材分工明确，没有同时保留和替换同一内容。
- 全局描述与段落 cue 一致；安静主歌、强副歌等变化标明各自位置。
- 排除项独立，未排除用户要保留的声音。
- 用声音特征表达风格，不要求冒充或克隆具体真人。
- 示例句可改写，未被当作已生成或已获认可的效果。
