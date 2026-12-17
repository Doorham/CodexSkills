# GPT Image 参数

GIF 参数于 2026-12-14 单独核验。2.6 其余选型与参数核验：2026-11-13；2.5 / 2 兼容段沿用 2026-10-17 的记录。用于具体设置与兼容性问题；不默认附在每份提示词后。第三方平台的别名、像素档位和可用字段须按该平台核实。

## GPT Image 2.6

依据 [2.6 提示词指南](https://developers.openai.com/api/docs/guides/image-prompting#gpt-image-26-prompting-guide) 和 [图像生成指南](https://developers.openai.com/api/docs/guides/image-generation)。以下是模型与请求设置，不放进提示词正文。

| 官方型号 | 何时考虑 |
|---|---|
| `gpt-image-2.6-sunburst` | 复杂布局、精细细节或精确编辑 |
| `gpt-image-2.6-flare` | 速度优先、快速迭代 |

用户已指定的型号和渠道直接沿用。需要比较 2.5 和 2.6 时，先比较同名型号（Sunburst 对 Sunburst，Flare 对 Flare）；保持提示词、参考图、尺寸、质量和输出格式一致，首次比较用默认复杂度。依据实际效果选择，不因升级重跑旧案例。

### 常用设置

| 字段 | 2.6 Image API 设置 |
|---|---|
| `complexity` | `low`、`medium`、`high`，省略时默认 `high`；控制出图前的规划 |
| `quality` | `auto`、`low`、`medium`、`high`、`xhigh`、`max`；控制渲染细节 |
| `size` | `auto` 或所选模型支持的像素尺寸；自定义两边为 16 的倍数，长宽比介于 1:3 和 3:1，再核对端点和输出格式的限制 |
| `background` | `auto`、`opaque`、`transparent`；透明位图选 PNG/WebP，并核对 alpha |
| `output_format` | 普通位图为 `png`、`jpeg`、`webp`；特殊输出见下 |
| `output_compression` | 仅 JPEG/WebP，0–100 |

布局或物体关系不对，先核对布局描述；比较 `complexity` 时固定 `quality`。布局已正确但小字或材质不清，再固定 `complexity` 比较 `quality`。局部改动可从较低复杂度试起；高复杂度并不保证更忠实。编辑请求省略 `input_fidelity`；2.6 不支持 `reasoning.summary`。

### 按需使用的输出与编辑能力

- **标记引导编辑**：仅在已获准编辑并允许用标记图时使用。Image API `/v1/images/edits` 的 `markup` 是与第一张输入图同尺寸（按方向校正后）的透明 PNG；在提示词说明标记指向和改动。不能同时用 `mask`。部分 2.5 型号也支持，不因此把普通参考变成编辑底图。
- **SVG**：Image API `/v1/images/generations` 的 `output_format="svg"`，`n=1`；不支持流式、局部图或压缩设置，不作为位图编辑输入。验收实际矢量文件，不能以位图改后缀代替。
- **GIF 短动画**仅在所选型号已开放 GIF 预览权限时使用。Image API 的[生成端点](https://developers.openai.com/api/reference/resources/images/methods/generate)和[编辑端点](https://developers.openai.com/api/reference/resources/images/methods/edit)均可设置 `output_format="gif"`。编辑仍需符合本 Skill 的授权范围。GIF 不支持流式输出、局部预览图、`mask` 或自定义压缩。
  - 仅 GIF 可传 `frame_count` 和 `frame_duration_ms`。`frame_count` 取 2–16 的整数，默认 9 帧。`frame_duration_ms` 为每帧的整数毫秒数，默认 200，编码时取最接近的 10 ms。两项都省略时，一轮约 1.8 秒。
  - 帧时长建议按[图像生成指南](https://developers.openai.com/api/docs/guides/image-generation#generate-animated-gif-output)的 20–2000 ms 设置。两个端点的参数参考列出最低 20 ms，另注明编码后每帧延迟上限为 655,350 ms。仅凭编码上限无法确认超过 2000 ms 的请求会被接受。
  - `size` 指单帧尺寸，默认 `auto`。自定义宽高均为 16 的正整数倍，须满足该型号的 GIF 尺寸限制。整次请求共用像素预算，超限时可减少帧数、缩小单帧尺寸或减少动画数量 `n`。

[Responses API 参考](https://developers.openai.com/api/reference/resources/responses/methods/create) 的 `image_generation` 工具列出 2.6 两型号。模型填在工具的 `model`，顶层 `model` 仍是主模型。工具未指定 `complexity` 时可能继承支持的外层 `reasoning.effort`，不能照搬 Image API 的默认说明。标记、特殊输出及第三方平台设置分别查所用端点或渠道，不能据官方 API 说明断言其界面已开放。

## GPT Image 2.5 / 2 兼容说明

### 模型

| 官方型号 | 建议用途 |
|---|---|
| `gpt-image-2.5-sunburst` | 对细节和质量要求较高的任务；官方也推荐用于精确编辑 |
| `gpt-image-2.5-flare` | 更重视生成速度的任务 |
| `gpt-image-2` | 用户明确保留的既有工作流 |

来源：[Sunburst 模型页](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst)、[Flare 模型页](https://developers.openai.com/api/docs/models/gpt-image-2.5-flare)。

保留用户明确选定的完整型号。`gpt-image-2-5-sunburst` 等第三方拼写不是官方 API ID，不能跨渠道照抄。只说“2.5”也不能证明实际使用了其中哪一款。质量、速度与费用须以实际工作负载比较，不承诺固定提升幅度。

## 输出设置

来源：[Images API 生成参考](https://developers.openai.com/api/reference/resources/images/methods/generate)。

| 字段 | 2.5 可用值或限制 |
|---|---|
| `quality` | `auto`、`low`、`medium`、`high`、`xhigh`、`max` |
| `size` | `auto` 或符合约束的 `WIDTHxHEIGHT` |
| `background` | `auto`、`opaque`、`transparent` |
| `output_format` | `png`、`jpeg`、`webp` |
| `output_compression` | 仅 JPEG/WebP，0–100 |

自定义尺寸：两边均为16的倍数，最长边不超过3840，长短边之比不超过3，总像素在655360至8294400之间。超过3686400像素的输出为实验性；2560×1440本身不超过此阈值。

可用的精确比例示例：

| 比例 | 尺寸 |
|---|---|
| 1:1 | 1024×1024 |
| 4:3 / 3:4 | 1536×1152 / 1152×1536 |
| 16:9 / 9:16 | 1536×864 / 864×1536 |
| 16:9较大输出 | 2560×1440 |

这些尺寸是按官方约束计算的示例，不是固定档位表。1080×1920的1080不能被16整除；不要直接用于此 API。不能用3:2文件冒称4:3，或声称正文比例会覆盖 `size`。渠道不支持目标尺寸时说明实际选项及影响，不静默改比率。

2.5支持透明输出，应使用 PNG/WebP 并设置 `background="transparent"`；验收检查真实 alpha，棋盘格图案不等于透明。GPT Image 2的透明能力目前为预览，不再沿用旧包“不支持透明”的结论。

## 质量、输入与调用边界

密集标签和细小文字可优先考虑 `high`，但不覆盖用户指定设置；`xhigh`、`max` 是可用档位，不是默认必须。质量档不能保证拼写、布局或保持效果，也不等同于分辨率。GPT Image 2仅有 `auto`、`low`、`medium`、`high`，不能照搬2.5新增档。

来源：[图像生成说明](https://developers.openai.com/api/docs/guides/image-generation)、[编辑 API 参考](https://developers.openai.com/api/reference/resources/images/methods/edit)。

不从旧1/1.5模型复制 `input_fidelity`：GPT Image 2要求省略；当前编辑字段说明没有为2.5列出可调支持，不能声称2.5支持此调节。若交付可执行请求且依赖此字段，再核实目标端点与当前文档。

Images API把图像型号直接写在 `model`；Responses API顶层是支持工具调用的主模型，图像型号放在 `image_generation` 工具的 `model`。本 Skill 不提供自动调用脚本；输出提示词或参数建议不等于已执行请求。
