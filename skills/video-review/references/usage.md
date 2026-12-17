# Video Review

以下命令仅供 GPT-6.2 及以下版本使用。GPT-6.3 直接用原生视频理解，跳过本地工具。

本地工具读取视频，输出带真实时间的总览图、独立帧和一行 JSON，供 agent 做画面分析、版本对照和局部复查，按需增加对白自动转写。源视频和用户音轨只读，默认产物在 `~/.codex/cache/video-review`。

当前工具版本为 `2.2.4`，JSON 主版本为 `2`。主要面向 30 秒以内短片。默认 `--audio off`。`--audio speech` 使用本地 whisper.cpp CPU、Whisper small-q5_1 与 Silero VAD 转写对白。

## 使用

用户在对话中提供视频文件或本地路径，并说“帮我看画面”“对照这两个版本”或“看看3到5秒该怎么改”即可。下面的命令供对话内部调用，不是要求用户手动操作的界面。

以下示例使用默认安装目录。若安装时指定了 `-Destination`，应将入口替换为该 Skill 目录下的 `scripts\video-review.cmd`，也可在该目录调用 `.\scripts\video-review.cmd`。

普通画面初看，均匀取样 16 帧：

```powershell
& "$env:USERPROFILE\.agents\skills\video-review\scripts\video-review.cmd" "D:\path\video.mp4" --mode uniform
```

镜头切换是关注重点时使用混合采样。不指定模式时，CLI 保留原来的 hybrid 默认值：

```powershell
& "$env:USERPROFILE\.agents\skills\video-review\scripts\video-review.cmd" "D:\path\video.mp4" --mode hybrid
```

复查局部动作，或查看指定时间：

```powershell
& "$env:USERPROFILE\.agents\skills\video-review\scripts\video-review.cmd" "D:\path\video.mp4" --mode uniform --range 2.8:4.8 --samples 8
& "$env:USERPROFILE\.agents\skills\video-review\scripts\video-review.cmd" "D:\path\video.mp4" --at 2.8,3.2,3.6,4.0 --hd
```

两个视频分别调用同一入口，先确定对应动作/镜头，再比较相关帧。工具当前不自动做语义匹配、视频剪辑或音画同步分析；节奏不同的两个版本不能直接用相同秒数代表相同内容。

需要理解角色对白时增加语音转写；默认识别中文，已知英文可用 `--audio-language en`，语言不明可用 `auto`：

```powershell
& "$env:USERPROFILE\.agents\skills\video-review\scripts\video-review.cmd" "D:\path\video.mp4" --mode uniform --audio speech --audio-language zh
```

只检查视频 8–16 秒的画面和对白，避免为局部问题处理整片：

```powershell
& "$env:USERPROFILE\.agents\skills\video-review\scripts\video-review.cmd" "D:\path\video.mp4" --mode uniform --range 8:16 --samples 8 --audio speech
```

使用用户已分好的 vocal 音轨。下面假定 `vocal.wav` 的 0 秒对应视频 5 秒，审阅视频 8–16 秒；若与原片从 0 秒完整对齐，省略 offset 或设为 0：

```powershell
& "$env:USERPROFILE\.agents\skills\video-review\scripts\video-review.cmd" "D:\path\video.mp4" --mode uniform --range 8:16 --audio speech --audio-source "D:\path\vocal.wav" --audio-offset 5
```

这些是供对话替换成真实路径后执行的示例。`--audio-offset` 可为负数，含义始终是“独立音轨 0 秒对应视频的第几秒”；无需为 `--range` 再改 offset。`--at` 只控制取帧点，不缩短音频窗口；限定音频请用 `--range`。音频单次窗口最多 60 秒，较长源需选取区间。多音轨未指定时使用第一条并给出警告；要选择第二条用 `--audio-stream 1`，序号从 0 开始，独立音轨文件也遵循相同规则。

## 参数

| 参数 | 行为 |
|---|---|
| `--mode hybrid\|uniform` | 场景切点混合采样 / 均匀采样；默认 hybrid |
| `--samples N` | 初看默认 16，单次 1–64 帧；按问题局部复查不受一次总览限制 |
| `--at t1,t2,...` | 指定播放器时间，覆盖 mode/samples 的取样方式；最多 64 个时间点 |
| `--range start:end` | 按视频播放器时间限定画面与音频复查区间，可省略一端，例如 `:3` 或 `2:` |
| `--width N` | 普通图中每个画面的宽度，默认 480，允许 160–1920 |
| `--hd` | 同时提取足够清晰的独立帧，并输出每格宽 1280 的高清总览图 |
| `--out DIR` | 输出到指定目录并强制重算。可用中文路径，复用该目录会覆盖同名生成文件 |
| `--audio off\|speech` | 默认 off；speech 转写对白 |
| `--audio-stream N` | 所选来源中的音轨序号，从 0 开始；省略时选第一条，多轨时警告；须启用 audio |
| `--audio-language CODE` | 语音语言，默认 zh；可用 en 等小写语言代码或 auto |
| `--audio-source PATH` | 用户提供的独立音轨或 stem，用于替代视频内音轨；须启用 audio |
| `--audio-offset SECONDS` | 独立音轨 0 秒对应视频的第几秒，默认 0；仅用于 audio-source |
| `--json` | 兼容参数；正常运行的 stdout 始终为一行 JSON |
| `--help` | CLI 帮助，文本输出，退出 0 |

## 对白转写

自动转写可能漏词或错字，人名、专有词、混响、重叠说话和配乐遮盖会影响准确性。`no_transcript` 表示没有获得转写，不等于原片一定没有人声。Silero VAD 辅助识别语音活动。

用户可按需提供已分好的 vocal / bass / drums / others，通过外部音轨参数读取，含对白的音轨可用于转写。本包不内置分轨模型，不依赖 PyTorch。音频按需启用，纯画面保持原流程；素材、CPU 和缓存会影响处理耗时。

输入视频、默认缓存和指定输出目录均可使用中文路径。生成的 WAV 或识别结果目录含非 ASCII 字符时，正式入口会依次尝试在 Skill 的 `.runtime` 和系统临时目录中创建可写的 ASCII 工作目录，识别结果写回原输出目录。若提示 `No writable ASCII workspace`，先检查这两处的路径和写入权限，也可对所需区间指定可写的 ASCII `--out` 目录重试，保留原视频文件名。

## 时间与结果

JSON `frames` 中每帧包含：

- `requested_t`：原始请求时间。
- `t`：实际抽到的帧在播放器中的时间，单位秒；用于图中标签和问题定位。
- `source_pts`：该帧原始媒体时间戳；非零起始视频可能与 `t` 不同。
- `path`：独立 JPEG 的绝对路径。

请求时间不一定恰好存在一帧。工具从解码结果读取真实时间，并在片尾无后续帧时返回有效的末帧，不能把请求值伪装为精确帧时间。`media.start_time` 给出时间原点；实际区间边界以返回帧记录为准。

`contact_sheets` 是总览图绝对路径。`tool_revision` 用于区分实现及缓存版本。默认 `audio.status` 为 `off`；启用后，读取音频总状态、`speech` 状态及 `warnings`。

音频时间和证据约定：

- `audio.speech.segments[].start` / `end` 是原视频播放器时间，已包含范围起点和独立音轨的对齐关系，可直接对应画面；不要再次加 offset。
- 同一片段的 `input_wav_start` / `input_wav_end` 及其他 `input_wav_*` 字段属于识别输入 WAV 的局部时间轴。`input_wav_to_video_offset_seconds` 用于局部秒数到视频秒数的换算。底层识别器输出文件也不能直接当作原视频时间使用。
- `evidence` 为 `automatic_speech_recognition_unreviewed`；转写文字未经人工校验，时间段边界为自动估计值。
- `audio.input` 保留所选音轨序号、语言、采样率、声道、原始起始时间和参考文件等信息。媒体非零起点、音轨晚开始、真实时间戳空档与范围裁切按播放器时间处理，空缺处补静音，不把后续声音前移。
- 识别输入是 16 kHz 单声道 WAV；`reference_path` 指向保留声道的 48 kHz PCM 派生参考，并非原压缩码流副本。声道相消严重时可能退回最强声道并警告，此时识别输入只保留所选声道。

音频状态和警告会说明无音轨、缺依赖或处理错误，语音结果还可能为 `no_transcript`。音频失败时已成功生成的画面仍可使用。

- 退出 **0**：成功，无警告。
- 退出 **2**：有 `warnings`，仍可查看已成功生成的产物；语音处理可能失败，须看对应状态；缓存命中保留同样语义。
- 退出 **1**：失败，一行 JSON 提供 `error`；参数错误同样使用此形式。

场景检测超时、失败或未发现切点时会改用均匀采样并给出警告。正式入口先检查配置中的 FFmpeg 和 ffprobe，引用失效时按 [安装说明](install.md) 修复。核心脚本收到无效的 `VIDEO_REVIEW_FFMPEG` 或 `VIDEO_REVIEW_FFPROBE` 路径会直接报错。程序可用但 ffprobe 探测媒体失败时，画面分支会尝试解析 FFmpeg 输出并给出警告，未知旋转保留为未知。语音分支需要 ffprobe 选轨和对齐时间轴，须单独核对音频状态。


## 安装与缓存

见 [安装说明](install.md)。日常入口读取安装时验收的运行配置，复用抽帧与音频缓存；缓存键包含程序版本、源码与关键参数，音频还包含来源、范围、偏移、语言和模型身份，损坏产物会重建。安装时的完整功能检查不在每次审阅时重跑，日常仍会轻量检查程序存在并用 `-version` 核对显式配置的媒体程序身份。语音及画面处理在本地执行；仅首次缺少合格 VC++ 运行库且无缓存时，安装流程需要从微软联网补缺。
