# Kling 4.5 Preview writing

Use [product scope](official-baseline.md#kling-45-preview) for availability and [API rules](api.md#45-preview) for field limits. The [release examples](https://kling.ai/blog/kling45preview-is-now-live-subscribers-get-early-access?tab=all) show action chains, moving cameras, multilingual reactions and evolving music. The structures below are writing aids, not platform syntax.

## Choose what the model should decide

- In [Studio Keyframes](https://kling.ai/feature/kling-4-5-preview), distinguish visual endpoints from reference assets. If paired frames span a sequence, state the opening, the reason and point for each necessary cut, and how the last shot reaches the supplied end frame. Do not insert a cut merely because the shot size changes. The web aspect-ratio menu is not an API image-to-video parameter.
- Resolve speech by speaker. For example, “店主用香港粤语轻声问：‘食咗饭未呀？’” requests Cantonese. “店主用带四川口音的普通话轻声问：‘吃饭了吗？’” requests accented Mandarin. Preserve the requested language and wording. A regional accent does not authorize rewriting a supplied line.

- For an open idea, design the situation, turning point and end state. Apply [视频成稿规范](video-direction.md) in Director and Precision alike. Leave incidental details flexible while resolving the viewpoint, action and sound that carry the story. Permission to cut does not settle where to cut. A draft uses the same writing standard.
- For a locked script, preserve cut points, words, positions, timing and what must be visible at each beat. State whether the take is continuous. In a precise API brief keep the same authored requirements even if Precision is unavailable. Do not insert mode names in the text.
- For a first frame, begin with the next visible change. For a pair, account for the distance, body movement, lighting or prop state needed to arrive at the last frame. Extra images intended as references are not interchangeable with endpoints.
- Prefer native multi-image references when supported. Only before the full 4.5 release, on a Preview surface without native multi-image references, consider the [Positive 单图首帧变通法](positive-first-frame-sheet.md) if a disposable opening and a hard cut are acceptable. Preserve a mandatory scene opening. The sheet is a single input and cannot bind its cells independently.
- For a draft, write the performance as intended for the final. If the user only wants to convert an eligible API draft, no creative prompt goes into conversion. A requested revision gets a complete new prompt for a new generation.

## Plan the visible and audible sequence

1. Track the action through cause, contact and consequence. At a cut, carry forward who holds what, which side each person occupies, the direction of movement and any change that cannot reset. Audit the final shot against the brief.
2. For travel, choose a starting viewpoint, the subject to follow, a visible cue for reframing and a destination. When the audience discovers something with the camera, begin the reaction only once that cue is perceptible. For a [focus pull](https://kling.ai/blog/rack-focus?tab=all), give near and far subjects, initial focus, trigger, speed and final focus. Keep a fixed camera fixed.
3. For dialogue, retain language and exact lines. Give the listener a visible response and time to react. Bind synchronized effects to the relevant motion, carry ambience across cuts where needed, and describe a music change at its dramatic cue only if wanted.
4. With fixed cuts or music, check usable frames, the key action and latest completion per shot before writing. Count only the time the event is visible. Preserve precise edit points. Round the total requested generation duration up once, keeping any headroom separate from the edit. Do not round each shot, stretch the performance or invent extra business. Resolve a real timing conflict before submission.

## Original examples

### Text, 36 seconds, cuts permitted

A 4.5 Preview text request can cover the whole sequence in one pass. The shot lengths here serve this story alone.

```text
雨夜，最后一班渡轮靠岸。渡口暖黄的棚灯照着湿木板，河面是深蓝色。穿黄雨衣的小女孩一直在画面左侧，灰外套的父亲在她右边。只听现场声和对白，无配乐、无字幕。

0–8秒，岸边平视中远景，父女并肩坐在长椅上看向右前方的渡轮。镜头起初不动。跳板落地，铁链哗啦一响，女孩双脚踩地，探身去看下船的人。父亲还坐着，替她把快滑下去的帽兜向后捋好。

8–17秒，切到女孩背后的过肩中景，黄色帽兜占左下角，跳板从右后方向左前方延伸。镜头随她的视线缓慢向右摇。最后一对旅客拖着行李从她面前经过，跳板空了。她小声问：“是不是又没赶上？”轮子声渐远，河水还在拍岸。

17–26秒，切回两人正面中近景，女孩仍探着身，父亲顺着她的目光往船上看。父亲吸了口气，刚要开口，画外传来女人熟悉的两声短哨。女孩先抬眼，认出声音后猛地站起，父亲抬头笑了。

26–36秒，切至女孩肩后中景，镜头从她站起后的视线高度向前跟拍。船舱门里走出一位蓝衣女人，抬起手里湿漉漉的红风筝。女孩喊“妈妈！”，沿木板跑向她。女人走下跳板，在岸边蹲下张开双臂。镜头随女孩减速，停在母女抱紧的侧面中景，红风筝在她们身后被河风吹得轻轻颤动。
```

### Paired frames, 8 seconds, one take

Here the two supplied frames have matching framing and opposite focus. Use the actual asset designations. This example uses plain upload order.

```text
图1是起始画面，图2是结束画面。固定机位中近景，一镜到底。近处左侧的玻璃杯清晰，右后方门边的女人虚焦，她侧身望着门外。镜头位置、焦距和构图保持稳定。

0–3秒，一滴水沿杯壁往下滑，焦点留在杯沿。门外传来两下轻敲，第二声落下时女人转头望向屋内。
3–5秒，焦点平滑地从杯沿移到女人眼睛上，杯子逐渐虚化，门框位置始终不动。
5–8秒，女人认出屋里的人，眉间松开，轻轻笑起来，落到图2的视线与神情。窗外细雨声始终很轻。
```

For a requested 480p API test, an example text-only body is below. Return a payload only if requested. Never submit an example as a production job.

```json
{
  "prompt": "固定机位近景，一镜到底。前景一盏黄铜台灯亮着，后景老人低头读信。门铃响起，老人抬眼望向门口，焦点随他的反应从灯罩缓慢移至他的眼睛。纸页轻响，雨声从窗外传来。",
  "settings": {
    "duration": 8,
    "resolution": "480p",
    "aspect_ratio": "16:9",
    "prompt_mode": "director"
  }
}
```
