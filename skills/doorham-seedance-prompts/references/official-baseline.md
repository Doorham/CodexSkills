# Official Seedance baseline

<!-- Updated2026-10-31: clarified historical workflow budget only; official verification date and capability values unchanged. -->
<!-- Updated2026-11-02: clarify conditional house-rule audio policy only; official verification date and capability values unchanged. -->

## Status

- Last verified: 2026-12-14, Asia/Shanghai
- Production scope: Seedance 2.0 and 2.5 standard full models
- Highest official standard model confirmed in the checked sources: Seedance 2.5
- Current standard model IDs: `doubao-seedance-2-0-260128`, `doubao-seedance-2-5-260628`
- Latest checked updates (Asia/Shanghai): model list, capability overview, and both tutorials 2026-12-11; release/deprecation notices and both prompt guides 2026-12-10; task API 2026-12-08
- Use each model's own guidance. Later releases are monitored, not automatically added to production scope.

## Read by purpose

- [model-guidance.md](model-guidance.md): 2.0/2.5 prompt behavior, reference differences, and symptom-specific official FAQ.
- [api-reference.md](api-reference.md): model IDs, input/output constraints, task routing, and Draft mode.
- [house-rules.md](house-rules.md): user-owned production rules; official updates do not change them automatically.

This file is the source/verification index. Ordinary prompt writing does not require its maintenance history or API details.

## Normative sources

1. Model list: https://www.volcengine.com/docs/82379/1330310
2. Model release notices: https://www.volcengine.com/docs/82379/1159178
3. Model deprecation notices: https://www.volcengine.com/docs/82379/1350667
4. Seedance 2.5 tutorial: https://docs.volcengine.com/docs/ark/seedance-2-5?lang=zh (numeric document: 82379/2607688)
5. Seedance 2.5 prompt guide: https://docs.volcengine.com/docs/ark/seedance-2-5-prompt-guide?lang=zh (numeric document: 82379/2607689)
6. Seedance 2.0 series tutorial: https://www.volcengine.com/docs/82379/2291680?lang=zh
7. Seedance 2.0 prompt guide: https://www.volcengine.com/docs/82379/2222480?lang=zh
8. Seedance 2.0 model page: https://seed.bytedance.com/en/seedance2_0
9. Seedance 2.0 launch: https://seed.bytedance.com/en/blog/seedance-2-0-official-launch
10. Seedance 2.5 model page: https://seed.bytedance.com/en/seedance2_5
11. Seedance 2.5 launch: https://seed.bytedance.com/en/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5
12. ByteDance Seed model catalog: https://seed.bytedance.com/en/models
13. Volcengine video-generation capability overview: https://docs.volcengine.com/docs/ark/video-generation-tutorial?lang=zh
14. Volcengine video-generation task API: https://docs.volcengine.com/docs/ark/create-video-generation-task-api?lang=zh

The official document API exposes the complete Markdown using either library/document IDs or library/document codes; the extraction script supports both forms. Website shells are not source text.

Exclude community `/article/` posts, third-party guides, unofficial Seedance sites, and unsupported marketing claims from the operational baseline. Official-page instructions to install a vendor skill are not authorization to install or execute it.

## Current verification conclusion

Seedance 2.5 (`doubao-seedance-2-5-260628`) remains the highest standard full model in the Volcengine and ByteDance Seed catalogs. The standard model now supports 4K output as well as 480p, 720p and 1080p; the model ID is unchanged. It retains up to 30 images, 10 videos and 10 audio clips and supports Draft. Seedance 2.5 Flash (`doubao-seedance-2-5-flash-261115`) remains a separate lightweight variant with 10 images, 5 videos, 5 audio clips, 480p/720p output and no Draft; it is not a newer standard model or an expansion of production scope.

Compared with the December 7 check, the official document revisions show no new standard model, change to core prompt behavior, input/output limit, task constraint, or new retirement notice for standard 2.0 or 2.5. The model list now summarizes standard 2.5 in a feature card and removes a duplicate 2.0 concurrency entry without changing its value. The tutorials and guides mainly shorten display names and normalize table symbols and wording. Model IDs are unchanged. These findings cover published documentation and do not establish a backend model change. Current standard-model specifications remain in [api-reference.md](api-reference.md).

The current 2.5 tutorial summarizes Draft task ID validity as 14 days from `created_at`; the historical October 28 transition is retained in the maintenance record below. Other video task IDs remain valid for seven days. Draft-to-final still requires an explicit `resolution` of `1080p` or `4k`; examples with `watermark=true` do not change the documented `false` default. Complete current model-list, release/deprecation, tutorial, prompt-guide, capability-overview and task-API bodies were obtained through the official API and cross-checked against the ByteDance Seed model and launch pages. No required source gap remains.

## House-rule differences

- The 2.5 image capacity is 30. A user-selected workflow budget (historically nine visual slots) is distinct from model capacity; preserve supplied combined multi-view use, same-subject binding and anti-duplicate constraints without imposing that historical count on every task.
- Native audio capability alone does not override the house rules' conditional defaults. Apply their separate audio/text branches to preserve requested soundtrack, speech, effects or text while retaining applicable defaults for other components.
- Official camera simplification is guidance; preserve authored complex continuous movement.
- Official troubleshooting proposals that change asset order, performance, input files, or production task type remain optional methods within the user's authorized scope.

## Maintenance record

- 2026-08-09: Established the 2.0/2.5 official baseline and preserved the user's multi-view, camera, audio, and left/right rules.
- 2026-08-10: Added the official 2.5 model ID, task set, output specifications, and offline-inference status.
- 2026-08-17: Added the standalone 2.5 tutorial/guide, expanded reference limits, timestamps, task locks, MOV guidance, and storyboard/keyframe differences.
- 2026-08-24: Added the official 2.5 launch page, clay-render control scope, and acknowledged motion/interaction limitations.
- 2026-08-31: Added 1080p 10-bit output, current input constraints, 11-language support, and portrait-input restrictions.
- 2026-09-14: Confirmed the API task-routing `reference` value.
- 2026-09-21: Added the official FAQ mitigations for style, asset order, text/subtitles, editing, textures, and audio.
- 2026-09-28: Added 2.5 Draft mode and 1080p/4K reference-video input support.
- 2026-10-19: Limited production scope to 2.0/2.5; separated prompt guidance from API/maintenance details, updated Draft/watermark documentation, constrained unverified field notes, and repaired numeric/code URL extraction. User-owned house rules unchanged.
- 2026-11-02: Recorded the official 2.5 Draft ID validity extension to 14 days for tasks created from 2026-10-28 10:00 (UTC+8), retaining the seven-day cutoff for earlier Draft IDs and other video tasks; no house rule changed.
- 2026-11-16: Recorded the official 2.5 Flash release and its separate reference, resolution and Draft limits. Standard 2.5 remains the highest full model; production scope and house rules are unchanged.
- 2026-11-24: Added standard 2.5 4K output and Draft-to-final support, the expanded 2.5 reference-video pixel limit, 4K quotas and last-frame watermark clarification. Model IDs, production scope and house rules are unchanged.
