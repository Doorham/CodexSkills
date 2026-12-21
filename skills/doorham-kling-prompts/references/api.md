# Kling developer workflows

Checked 2026-12-21 for 4.5 Preview, full 4.0, Flash, Image 4.0, selected 3.x operations and base pricing. Other entries retain the 2026-12-18 check. Sources include [API Updates](https://kling.ai/document-api/updates/api.md), the [operation index](https://kling.ai/document-api/llms.txt) and [video capability map](https://kling.ai/document-api/guides/capability-map/video.md). Use this for a developer brief, an explicit payload or a feasibility check. For Studio use [the product baseline](official-baseline.md). For MCP, CLI or a third-party wrapper check which fields the actual tool exposes.

## Request shape

Before submitting an authorized video generation, apply the [video writing and submission checks](video-direction.md) to the final text and actual bindings. A valid request shape alone cannot establish scene readiness. A draft conversion without a prompt follows its own eligibility checks below.

- Use the current operation's path and fields. New API examples use [Bearer authentication and a model-specific path](https://kling.ai/document-api/guides/get-started/quick-start.md). Get the domain and credentials from the intended service environment. Keep secrets out of prompts, logs and examples.
- For 4.x text-to-video use top-level `prompt`. For image-to-video, Omni and image creation use `contents` with a `{"type":"prompt","text":"…"}` item and typed materials. A task-local `id` referenced as `@id` is distinct from a library `element_id`, a `voice_id`, a task ID and an output ID. Assign unique IDs to referenced items, map each to its actual material and duty. Use the endpoint's URL or supported Base64 field. Do not pass a local path as a public URL or upload unapproved inputs.
- For 4.x generation images use JPEG/PNG, ≤30 MB each, both dimensions ≥300 px and width/height 0.4–2.5. Recheck separate library creation and older endpoints. User-facing prompts retain the actual platform labels or plain upload-order designations. Put fields and costs outside the creative text.
- For character budgets below, E and N denote English and non-English character counts. A pair A/B means `E/A + N/B ≤ 1`. These limits differ from product token counts and visible text limits. Recount the final prompt including references after changing inputs. If over, remove duplication first and retain required content. If still over, explain the conflict and offer a compatible plan.
- For fixed timing set the supported duration explicitly. In these 4.x video endpoints a field overrides prompt timing. With no field an explicit prompt duration can override the fallback. Resolve mismatches before delivery. Check the selected tier, number of outputs and actual rate before any paid action.

## 4.5 Preview

[Text](https://kling.ai/document-api/api/video/4-5-preview/text-to-video/create-text-to-video.md) · [Image](https://kling.ai/document-api/api/video/4-5-preview/image-to-video/create-image-to-video.md) · [Query](https://kling.ai/document-api/api/video/4-5-preview/text-to-video/query-text-to-video-single.md) · [Draft conversion](https://kling.ai/document-api/api/video/4-5-preview/draft-to-video/create-draft-to-video.md)

| POST path | Inputs and controls |
| --- | --- |
| `/text-to-video/kling-4.5-preview` | Required prompt. `settings.aspect_ratio` accepts 21:9, 16:9, 4:3, 1:1, 3:4, 9:16 or default `adaptive`. Adaptive uses an explicit prompt ratio, then 16:9. |
| `/image-to-video/kling-4.5-preview` | Exactly one `first_frame`, optionally followed by one `last_frame`. No standalone last, middle, free references, video, Element or voice. The create table has no aspect_ratio field. Check framing in the supplied images. |
| `/draft-to-video/kling-4.5-preview` | Existing eligible `draft_id` only as creative input. 1080p only, unchanged duration and ratio. No prompt or contents. |

For the first two routes: 52,000/22,000 characters. `settings.duration` is an integer from 3 through 45, fallback 30. `settings.resolution` defaults to `1080p`. **Explicitly set `480p` for a draft.** No separate draft boolean. Native audio and single/multiple shots are supported. Describe these in the prompt. No 3.0 shot switch or separate voice binding. `settings.prompt_mode` defaults to `director`. Only allowlisted enterprises may select `precision`. Without access, keep the authored beats and explain what cannot be selected.

### Draft handoff and recovery

1. Save the create response's `data.id` as the task ID. Use `GET /tasks?task_ids=…` under the same identity. Locate the matching task in `data[]`. Preserve the original job on reconnect. If a unique external ID was supplied, `external_task_ids` is an alternative query, mutually exclusive with task_ids.
2. For a succeeded 480p draft, retain the selected **`data[].outputs[].id`** as draft_id, its URL and `outputs[].expires_at` (Unix milliseconds). The conversion window is 14 days from success. File retention is 30 days. Deliver the available draft promptly. Adoption is the user's choice.
3. Only if conversion is authorized, check expiry, ownership, output and previous conversions. Example body for that endpoint, substituting the selected output ID: `{"draft_id":"<output-id>","settings":{"resolution":"1080p"}}`. Query the returned **new** task ID. The draft and every conversion are [separate charges](https://kling.ai/document-api/pricing/base/video.md) based on output duration.
4. With an expired or ineligible draft, recover the existing file if available. A local file, task ID or download URL cannot substitute for draft_id. Changed dialogue, framing, duration or references require a fresh generation brief. Explain the need for another paid task before submitting anything. Do not promise frame-identical restoration.

## 4.0 and Flash

On the full 4.0 text, image and Omni endpoints, the documented dynamic range values are `sdr` and `hdr`. Do not send `dolby_vision` or equate the paid HDR option to the separate Studio Dolby Vision selection. Web plan access and credit offers also do not establish API prices.

[4.0 manual](https://kling.ai/document-api/api/usage-guide/kling-4-0.md) · [Prompt guide](https://kling.ai/document-api/api/usage-guide/kling-4-0-prompt-guide.md)

| Route | Full 4.0 | Flash |
| --- | --- | --- |
| Output | 3–30 s, 720p / 1080p (default) / 4k. SDR default. Paid `settings.dynamic_range=hdr` only at 1080p/4k | 3–20 s, 720p SDR only |
| Text | [Full](https://kling.ai/document-api/api/video/4-0/text-to-video/create-text-to-video.md) | [Flash](https://kling.ai/document-api/api/video/4-0-flash/text-to-video/create-text-to-video.md) |
| Image | [Full](https://kling.ai/document-api/api/video/4-0/image-to-video/create-image-to-video.md) up to 10 keyframes, first → ordered middle → last as applicable | [Flash](https://kling.ai/document-api/api/video/4-0-flash/image-to-video/create-image-to-video.md) one first frame only |
| Omni | [Full](https://kling.ai/document-api/api/video/4-0/video-omni/create-omni-video.md) first / middle / last, free reference images, videos, Elements, up to 3 voices | [Flash](https://kling.ai/document-api/api/video/4-0-flash/video-omni/create-omni-video.md) first, free reference images, videos, Elements. No last, middle or voice reference |
| Omni video time, each and combined | 3–30 s | 3–20 s |

Both: 26,000/11,000 characters. Text accepts the six fixed ratios above (default 16:9). Image endpoints omit the ratio field. Omni also accepts `adaptive` (default). After explicit setting or prompt ratio, Omni looks to base video, then keyframes (prefer first frame), then a sole feature video, else 16:9. Fallback duration is 10 s except Omni with a base clip, where the service rounds that clip's duration to nearest integer. For a requested generation use the agreed whole-second target explicitly.

### Omni materials and sound

- Use `/omni-video/kling-4.0` for typed keyframes **with** motion, voice or other references. Order the images with `first_frame` first and `last_frame` last when present. Use `middle_frame` for ordered anchors and `refer_image` for identity, setting or style. Specify transitions in words. No dedicated Studio timeline precision is implied. Flash uses `/omni-video/kling-4.0-flash` and the narrower types above.
- Each route accepts ≤15 assets total. Count each asset once there, then apply every sublimit. ≤10 images including frames. ≤7 Elements including ≤3 video Elements. At most 5 video-bearing inputs across `feature_video` (borrow motion, camera or style), `base_video` (edit, at most one) and video Elements. Sum those durations too. Ordinary video files: MP4/MOV via URL, ≤300 MB, sides 700–4553 px, ≤8,294,400 pixels, ratio 0.4–2.5, 24–60 fps. The guide lists 24 fps generated output for video inputs.
- Both Omni endpoints default to `settings.audio=native`. For `original` supply a base or feature video, omit voice references and expect the base audio, otherwise the first feature video's audio. A video Element alone cannot supply it. If the user needs both preserved sound and new dialogue, resolve the soundtrack plan before promising a single request.
- [API billing](https://kling.ai/document-api/pricing/base/video.md): with no video input use output seconds O and the no-input rate. With video duration I use `O + max(I,O)` seconds and the corresponding video-input rate. Add full-model HDR charges on O only. Include video Elements and the edit source in I. Check the live rate and query usage. No Studio credit equivalence assumed.

## Image generation

[Image manual](https://kling.ai/document-api/api/usage-guide/kling-image-4-0.md) · [Writing guide](https://kling.ai/document-api/api/usage-guide/kling-image-4-0-prompt-guide.md) · [Image pricing](https://kling.ai/document-api/pricing/base/image.md)

All Image 4.0 routes require a nonempty prompt. Supply only needed references. An uncited attachment may still influence the result. Count input images and Elements as well as output images for pricing.

- [Standard](https://kling.ai/document-api/api/image/4-0/image-generation/create-image-generation.md) `/image-generation/kling-4.0` takes ≤10 combined `refer_image` and image-built `element` inputs. At 0–7 the budget is 50,000/21,000. At 8–10 it falls to **10,000/4,200**. Use 2k (default), 4k or 8k. Choose `settings.result_type=single` with `n=1…9` for independent results. For related frames choose `series` with `series_amount=2…10` (default 4) or `auto` only when variable count is acceptable. In series, n has no effect. Preserve returned order and group_id.
- [Long page](https://kling.ai/document-api/api/image/4-0/long-image-generation/create-long-image-generation.md) `/long-image-generation/kling-4.0`: 1k (default) or 2k, 166,000/71,000 characters, no library Elements. Set `settings.skill=ecommerce` for a product detail page with 1–3 required `refer_image` product images and optional `settings.length` of short, medium (default) or long. For `webpage` omit length and ordinary refer_image. Optional `style_refer_image` and `subject_refer_image` accept one each. This produces a visual design image. It cannot deliver live web code.
- The Dec 1 new API expansion includes Image 3.0, Omni and O1. It does not require migrating a working legacy integration. On the new endpoints [3.0](https://kling.ai/document-api/api/image/3-0-omni/image-generation/create-image-generation.md) accepts **one** ordinary reference at most, 1k/2k, and [3.0 Omni](https://kling.ai/document-api/api/image/3-0-omni/image-omni/create-image-generation.md) accepts multiple and adds 4k and series of 2–9 or auto. Both cap images plus Elements at 10 and prompts at 2,500 characters, images ≤10 MB. Check the actual endpoint before applying Studio guidance.

## Legacy video and Motion Control

- 3.0 Turbo [text](https://kling.ai/document-api/api/video/3-0-turbo/text-to-video/create-text-to-video.md) / [image](https://kling.ai/document-api/api/video/3-0-turbo/image-to-video/create-image-to-video.md): 3–15 s, 720p/1080p, native audio, only a first frame on image input. Text ≤3,072 characters (recommended ≤2,500), image prompt ≤2,500. For explicitly timed multi-shot use the documented ASCII format `shot 1, 3, 雨停在屋檐边; shot 2, 2, 镜头切近最后一滴水落下;` for a 5 s example. 1–6 shots, each ≥1 s, ≤512 characters of description per shot, durations sum to the target. Do not impose this syntax on 4.x.
- [3.0 Omni](https://kling.ai/document-api/api/video/3-0-omni/video-omni/create-omni-video.md): 3–15 s output, 720p/1080p/4k. One source video, 3–15.5 s, ≤200 MB. The timed-shot syntax and shot bounds above also apply here, with a total prompt limit of 3,072 characters (recommended ≤2,500). For `feature_video`, audio must be off and multi_shot true. For `base_video`, omit first/last frames, set multi_shot false, audio original or off. With video allow up to 4 images plus image-based Elements combined, **or** one video Element without images or image Elements. Without video allow 7 images and image Elements combined, reduced to 4 alongside up to 3 video Elements. For frame generation use first or paired first/last and ≤3 Elements. Check the linked combination rules for the exact materials.
- [3.0 Motion Control](https://kling.ai/document-api/api/video/3-0-omni/motion-control/create-motion-control.md): match body coverage and make the intended performer unambiguous. Image JPEG/PNG ≤50 MB, each side ≥300 px, ratio 0.4–2.5. Driver MP4/MOV ≤100 MB, sides 340–3850 px. `settings.character_orientation=video` accepts 3–30 s and up to one facial Element. `image` accepts 3–10 s without that binding. Audio original (default) or off, 720p/1080p. At least 3 s of continuous usable motion are needed. Difficult motion can shorten the output, so check actual usable duration when delivery depends on it.

## Recover without duplicating work

On a missing response, query the original task before considering a retry. Keep submitted/processing jobs. On failure use the returned message and [error codes](https://kling.ai/document-api/api/get-started/error-codes.md). On authentication failure check the selected service and current credentials without exposing secrets. For 1201 correct the specified field or invalid reference. For 1103 verify model permissions. For 1302/1303 reduce polling or concurrency. A 429 can also signal balance, quota or account restrictions. Do not automatically recharge, switch tiers or repeat a paid create. Preserve the brief, original material mapping and any existing result. For a prompt-only request return the usable text and identify any unresolved submission constraint.
