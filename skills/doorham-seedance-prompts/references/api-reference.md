# Seedance API and file settings

<!-- Updated 2026-12-14: clarify advice, execution and Draft review boundaries. -->

Use the relevant section for API questions, execution, file preparation, output configuration or related failures. Keep platform parameters outside ordinary video prompts. Parameter questions require only an answer. [Sources and verification date](official-baseline.md).

## Standard model output

| Model ID | Resolution | Duration | Other output |
|---|---|---|---|
| `doubao-seedance-2-0-260128` | 480p/720p/1080p at 8-bit; 4K at 10-bit | 4-15 seconds | 24 fps, MP4 |
| `doubao-seedance-2-5-260628` | 480p/720p at 8-bit; 1080p/4K at 10-bit | 4-30 seconds | 24 fps, MP4 or MOV |

Offline inference is not currently supported for these models. Standard 2.5 explicitly supports `resolution=4k`; input resolution and output settings remain separate. These rows describe standard full models, not Flash.

## Seedance 2.5 inputs

- Up to 50 assets: 30 images, 10 videos, 10 audio clips. Combined reference-video duration and combined reference-audio duration are each at most 30 seconds.
- Images: aspect ratio 0.4-2.5, each dimension 300-6000 px, below 30 MB. The prompt guide describes image references up to 4K.
- Videos: MP4/MOV, 480p/720p/1080p/4K, 24-60 fps, at most 200 MB. Each reference video may run 2–30 seconds. In an edit, the clip selected as the edit target must run 4–30 seconds. Identify the target explicitly when using several clips. All video inputs together must fit within 30 seconds. Aspect ratio 0.4-2.5, each dimension 300-6000 px, total pixels 407696-8847360. Supported video codecs are H.264/AVC and H.265/HEVC; MP4 audio supports AAC/MP3, MOV additionally supports PCM.
- Audio: WAV/MP3, 2-30 seconds per clip, at most 15 MB.
- Request bodies are limited to 64 MB; avoid Base64 for large files.
- Unusually sampled JPEGs can fail decoding. Convert to standard JPEG sampling, for example `ffmpeg -i input.jpg -pix_fmt yuvj420p fixed.jpg`, or PNG.
- Direct upload of real-person-face reference images/videos is unsupported; use the official portrait-authorized workflow where applicable.

## Seedance 2.5 task parameters

- All-modal task routing: `omni_reference_task_type` is `auto`, `reference`, `edit`, or `extend`; prompt intent must match the selected type or validation can fail.
- Editing: `ratio=adaptive`, `duration=-1`; duration follows the source and may differ slightly due to frame processing.
- Extension and first/last-frame tasks: `ratio=adaptive`; duration can be 4-30 seconds or `-1` where supported. Do not force a fixed ratio through prose when task parameters lock it.
- MOV is recommended for editing and extension. The documented MOV profile uses H.264, yuv444p, and PCM for color and audiovisual continuity.
- 1080p and 4K use 10-bit H.265/HEVC and may need a compatible player or transcoding.
- For 4K, the documented limit is 15 requests per minute and one concurrent task for both enterprise and personal users; lower-resolution quotas differ. These are service limits, not throughput guarantees.
- `watermark=false` is the documented default. Recent tutorial examples explicitly set it to `true`; examples do not change the default or the user's requested output.
- `return_last_frame=true` returns a JPEG at the output video's dimensions. Its watermark follows `watermark`: it is not unconditionally watermark-free.

## Seedance 2.5 Draft mode

1. Create a Draft with `draft=true`, `resolution=480p`, and the actual prompt, assets, and settings. Draft generation is billed independently at the 480p rate.
2. Deliver the Draft for the user's review. Assess structure, camera, action and intent only when asked. Follow the agreed decision on proceeding to final generation. Draft task IDs created on or after **2026-10-28 10:00 (UTC+8)** expire **14 days** after `created_at`; earlier Draft IDs retain the **seven-day** validity period.
3. Create the final using `content.draft_task.id`, the same `model`, and **explicitly pass `resolution` as `1080p` or `4k`**. `draft` can be omitted or `false`. Final generation is billed separately.

The final automatically reuses prompt, references, duration, ratio, `generate_audio`, and `omni_reference_task_type`. Do not send those fields again, even with identical values. The current reuse table gives no guarantee about `seed`. Output format, watermark, returned last frame, service tier, timeout, priority, callback, and safety identifier can be specified afresh; omitted values use model defaults rather than inheriting Draft settings.

The final's input-video token calculation uses the original Draft-stage input videos, not the generated Draft clip. Use only the stages covered by the user's authorization. A Draft request alone does not authorize the separately billed final.

Other video task IDs remain valid for seven days from `created_at`. The 14-day extension applies specifically to newly created Draft task IDs, not to final-video task IDs or every downloadable result URL.
