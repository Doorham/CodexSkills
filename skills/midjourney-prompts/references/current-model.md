# Current Midjourney model and syntax

Last full weekly verification: **2026-11-09 (Asia/Shanghai)**.

Latest weekly check: **2026-12-14 (Asia/Shanghai)**. Public feature documentation and GitHub reviewed. The official announcement feed could not be fully verified.

Targeted Skill audit: **2026-10-17**. Rechecked Version, Parameter List, Edit Model, and the No parameter page; this is not a new full weekly or GitHub verification.

This is a maintained snapshot. Midjourney behavior is volatile: when the user asks for the latest behavior, when a version is unspecified but parameters matter, or when this snapshot may be stale, refresh the official sources before answering.

## Sources and scope

Resolve rules by the specific feature, model, interface, and date. Use the Version chart for model compatibility and feature-specific documentation for syntax exceptions; a general summary must not override a documented exception. Treat a newer scoped announcement as evidence for its stated interface, and label unresolved contradictions.

1. [Version and compatibility chart](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version)
2. [Prompt Basics](https://docs.midjourney.com/hc/en-us/articles/32023408776205-Prompt-Basics)
3. [Parameter List](https://docs.midjourney.com/hc/en-us/articles/32859204029709-Parameter-List)
4. Feature-specific pages on `docs.midjourney.com`
5. Announcements on [updates.midjourney.com](https://updates.midjourney.com/)
6. The verified [Midjourney GitHub organization](https://github.com/midjourney); its [`docs` repository](https://github.com/midjourney/docs) is explicitly deprecated.

Web/Alpha changes and their dated official sources are in [web-workflows.md](web-workflows.md); read that file only for the relevant interface workflow.

## Model routing snapshot

| Need | Prefer | Important constraint |
|---|---|---|
| General image generation | V9 | Default since 2026-12-09; keep an explicitly requested older model |
| Person, object, vehicle, or creature identity/reference composition in V8.X | V8.2 Edit Model | Accepts up to four reference images and replaces Omni/Character Reference for V8.X |
| Legacy identity workflow in V7 | V7 with Omni Reference | `--oref` and `--ow` remain V7-only |
| Anime and Eastern illustration aesthetics | Niji 8 | Launched 2026-11-24; separate model family with its own editing model and up to two references |
| Legacy multi-prompt weights or Character Reference | V6.1/V6 as applicable | Verify the exact legacy feature before switching |

V8.2 was default from 2026-07-24 through 2026-12-08. V9 edits route through an updated V8.2 Edit Model; this is not a native V9 editing model. The older Editor interface is marked replaced for V9. Source: [Version](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version).

## V9 and V8.X compatibility

The Version chart confirms these common controls for V9 and V8.X; feature pages supply their ranges:

| Control | Range or meaning |
|---|---|
| `--ar` | Default `1:1`; maximum `14:1` SD, `4:1` HD. Use integer ratios. |
| `--s` | `0–1000`, default `100` |
| `--c` | `0–100`, default `0` |
| `--w` | `0–3000`, default `0`; experimental, not fully compatible with seeds |
| `--seed` | Integers `0–4294967295`; approximately 99% identical for V8.X/V9 controlled comparisons, not a permanent identity/style lock |
| Inspiration images / `--iw` | `0–3`, default `1`, explicitly confirmed for V9 and V8.X; Niji 8 instead lists `0–2`, default `1` |
| `--sref` / `--sw` | Style references; weight `0–1000`, default `100`; `--sw` does not control Moodboards |
| `--p` | Personalization/Moodboards; inspect the actual selected profiles |
| `--raw`, `--no`, `--tile`, `--exp` | Supported; apply the scoped restrictions below |

Sources: [Version](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version), [Stylize](https://docs.midjourney.com/hc/en-us/articles/32196176868109-Stylize), [Chaos](https://docs.midjourney.com/hc/en-us/articles/32099348346765-Chaos-Variety), [Weird](https://docs.midjourney.com/hc/en-us/articles/32390120435085-Weird), [Seeds](https://docs.midjourney.com/hc/en-us/articles/32604356340877-Seeds), [Inspiration Images](https://docs.midjourney.com/hc/en-us/articles/32040250122381-Inspiration-Images), and [Style Reference](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference).

### V9 additions

- `--thinking` or the Image menu enables Thinking during V9 generation. V8.2 Thinking remains a rerun workflow.
- V9 adds `--tile x` and `--tile y` for one-axis repetition; plain `--tile` repeats both ways.
- The [Prompt Basics](https://docs.midjourney.com/hc/en-us/articles/32023408776205-Prompt-Basics) web text threshold is 4,096 characters for V9 versus 1,024 for V8.X, above which text is shortened/reworded. These platform thresholds do not change this Skill's user-set **English 1000 / Chinese or mixed 500** hard limits.
- V9 Draft is supported in the Version chart. Its exact batch size, dimensions, Discord syntax, and Conversational behavior are not established by the still-V8-focused Draft article; do not transfer V8's 24-image workflow to V9.

Source for V9 feature support: [Version](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version).

### Resolution and GPU cost

V8.X/V9 use SD and HD; at `1:1` these are 1024×1024 and 2048×2048. The new 4K upscaler replaces Subtle/Creative for both families and produces 4096×4096 at `1:1`. “4K” is not a universal 4096px edge cap: the official `16:9` example is 5824×3264, with possible small dimension variations. See [Upscalers](https://docs.midjourney.com/hc/en-us/articles/32804058614669-Upscalers) and [Image Size](https://docs.midjourney.com/hc/en-us/articles/33329374594957-Image-Size-Resolution).

The updated [GPU Speed cost table](https://docs.midjourney.com/hc/en-us/articles/32016412137741-GPU-Speed-Fast-Relax-Turbo) lists approximate GPU minutes:

| Job | GPU minutes |
|---|---:|
| V9 SD / HD | 1 / 2 |
| V9 variation / Draft | 1 / 0.5 |
| V9 4K upscale | 2.5 |
| V8.2 Edit Model SD / HD | 1 / 2.3 |
| V8.2 Thinking rerun SD / HD | 1.5 / 2 |

These are GPU time, not elapsed wait time. The Version chart separately retains 1.3 minutes for V8.X base HD; do not confuse base generation, Edit Model, and Thinking costs. A V9-specific Thinking cost is not separately documented in the inspected table.

### Restrictions and scoped legacy evidence

- V9/V8.X do not support `--q`, multi-prompt separators/weights such as `::2`, Omni `--oref`/`--ow`, or Turbo. Character `--cref`/`--cw` is a V6 workflow. Niji is a separate route, not an extra V9/V8 parameter stack.
- V8.2 Edit Model accepts up to four references and supports Inspiration images, Style References, Moodboards, Personalization, Raw, and `--hd`. It excludes `--tile`, and its results do not support Remix; the general Remix chart does not override this scoped restriction.
- The [Draft article](https://docs.midjourney.com/hc/en-us/articles/35577175650957-Draft-Conversational-Modes) still documents V8.1/V8.2 web-only batches of 24 at 512×512 for 0.4 GPU minutes, with Vary/Remix regenerating a selected image at SD/HD. The newer Version chart marks V8 Draft unsupported while confirming V9 Draft. This conflict remains unresolved; check the actual model and visible control. V8 Discord Draft is not established.
- The [April 2025 V7 announcement](https://updates.midjourney.com/v7-update-editor-and-exp/) documented `--exp 0–100`, default `0`, for V7. V8.X/V9 support is confirmed, but their numeric range remains unverified.
- Ordinary V8.1/V8.2 tiling improved on 2026-09-24. The [Tile page](https://docs.midjourney.com/hc/en-us/articles/32197978340109-Tile) still warns that upscaling often breaks seamless repetition. Do not assume the new 4K upscaler preserves tiling without checking the result.

## Parameter syntax

- Put parameters after all prompt text.
- Insert one space before each `--parameter`.
- Do not split the two dashes, add trailing punctuation to numeric parameter values, or place new visual prose after parameters.
- The feature-specific [No parameter page](https://docs.midjourney.com/hc/en-us/articles/32173351982093-No) explicitly permits comma-separated exclusions, such as `--no apples, pears`. Its list separators are an exception to the general Parameter List's punctuation summary. Each exclusion word is interpreted independently; positive wording for a wanted feature is safer than a multiword negation whose individual words change the meaning.
- Use current forms such as `--raw`, not stale community forms such as `--style raw` unless an older selected model explicitly requires them.
- Parameters configure generation; do not duplicate them with vague prose such as "make it widescreen" when `--ar 16:9` is present.

## Reference semantics

### V8.2 Edit Model and V9 editing routes

The Edit Model supports reference-based new generation, transformation, inpainting, outpainting, retexturing, and identity/object composition in V8.1/V8.2, replacing Omni/Character Reference there. It accepts up to four reference images. V9 editing routes back to this updated V8.2 model; Niji 8 has a separate model with up to two references. Operation permission follows SKILL.md; these capabilities do not authorize editing an asset.

For reference-based new generation, the output ratio follows the first reference by default; an intentional `--ar` can change it, and the user's default ratio does not automatically apply. Existing canvas editing and alpha safeguards are separate workflows; see [web-workflows.md](web-workflows.md) when those controls matter.

In the new web interface, choose `Edit with prompt` in Attachments. Older interfaces/articles use `Attach to prompt`, Quick Edit/Open Editor, or the Edit tab. The Edit Model article documents Discord `--edit URL1 URL2 ...` for its V8.X route; do not treat this as proof of a native V9 editing backend. Unlike ordinary Midjourney prompting, explicit instructions such as changing a subject, combining source elements, or showing another viewpoint are valid for this model. Describe the desired final image as well so the transformation remains visually constrained.

The Edit Model supports Style References, Moodboards, Personalization, Image Prompts, `--raw`, and `--hd`, but not `--tile`; its results currently do not support Remix. Style References and Moodboards may need reinforcing style language in the text prompt. As of the 2026-09-24 quality update, targeted inpainting and outpainting preserve unselected pixels more strictly, which makes repeated authorized local edits less destructive.

Reference selection and authorization follow SKILL.md. Model capability is not permission to further edit a generated result.

The Editor's version-specific visibility section says V8.X Edit Model results enter Create/Organize and are visible to other members unless Stealth is enabled, including results made from external images. Do not carry V7's external-image privacy behavior into V8.X; see [web-workflows.md](web-workflows.md).

Official source: [Edit Model](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model)

### Inspiration images (formerly Image Prompts)

Use for content, composition, and color inspiration in a brand-new image. In Discord, image URLs precede the text prompt. Describe the complete final image rather than editing instructions. In the new Attachments menu, images default to `Edit with prompt`; switch to `Use for inspiration` when that is the intended role. The official crop suggestion does not authorize altering supplied originals.

An image-only job needs at least two images; one image needs text. The older Image Prompt article prohibited Stylize/Weird without text, but the renamed article no longer states that restriction. Its current V9 applicability is unverified; use text when those controls matter rather than inventing a V9 ban.

Official source: [Inspiration Images](https://docs.midjourney.com/hc/en-us/articles/32040250122381-Inspiration-Images)

### Style Reference

Use for colors, medium, textures, lighting, and overall visual treatment, not subject identity. Keep the text prompt focused on content and avoid style terms that fight the reference. Multiple style references may be individually weighted in Discord. `--sw` is not compatible with Moodboards.

Use `--sref random` for discovery; after submission it resolves to a reproducible numeric style code. For V7 image Style References, `--sv 6` is the current default and `--sv 4` selects the older pre-June-2025 behavior. Do not add `--sv` to V8.X/V9 without current official confirmation.

An uploaded image cannot be converted directly into a numeric style code. The separate web-only [Style Creator](https://docs.midjourney.com/hc/en-us/articles/41308374558221-Style-Creator) makes custom codes through style selection; its previews use V7, even when the ordinary generation default is newer. See web-workflows.md for preview and code-stacking behavior.

Official source: [Style Reference](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference)

### Personalization and Moodboards

Use Personalization for learned taste and Moodboards for a broader curated aesthetic direction. Moodboard influence is adjusted with `--s`, not `--sw`.

The Personalization article still says there is no Global V8 profile; Global V7 works in V8.1/V8.2, while additional V8 profiles do not work in V7. It now lists Global Profiles for Niji 6–8. V9 profile support is confirmed in Version, but exact cross-version profile reuse is not specified; inspect the selected profile instead of assuming V7/V8 compatibility extends to V9. Moodboards cannot be combined with `--sw` or `--sv`.

Official sources: [Personalization](https://docs.midjourney.com/hc/en-us/articles/32433330574221-Personalization) and [Moodboards](https://docs.midjourney.com/hc/en-us/articles/39193335040013-Moodboards)

### Omni Reference

Use only for the legacy V7 likeness or form-consistency workflow. It requires text plus one reference and switches the job to V7. Default `--ow` is `100`; official guidance recommends normally staying below `400` unless high stylization requires more influence. V8.X/V9 reference composition uses the Edit Model route instead; Niji 8 has its own model.

Official source: [Omni Reference](https://docs.midjourney.com/hc/en-us/articles/36285124473997-Omni-Reference)

## Text in images

Put the desired words inside double quotation marks. Short Latin-alphabet words or phrases are most reliable. If lettering drifts in a new-generation brief, try Raw or lower Stylize in a complete regeneration prompt. For asset production, regenerate the complete asset in a new job. Outside asset production, further editing requires the user's explicit request to work on their edited image, as specified in SKILL.md.

Official source: [Text Generation](https://docs.midjourney.com/hc/en-us/articles/32502277092109-Text-Generation)

## 2026-12-14 verification note

Checked Version, Parameter List, Creating on Web, Modifying Your Creations, Upscalers, Inspiration images, Style/Omni Reference, Editor/Edit Model, Personalization/Moodboards, Draft/Conversational, Aspect Ratio, Image Size, Text Generation, Legacy Features, No, Tile, Stylize, Chaos, Weird, Seeds, Raw, Quality, GPU Speed, Prompt Basics, Style Creator, and Stealth.

Confirmed the V9 default, Niji 8, Thinking and one-axis tile support, 4K upscaling, changed GPU costs, renamed Inspiration images, and the new web menus. The explicit V8.X image-weight table closes the earlier V8.2 range gap. Some feature pages still show the old interface or omit V9, so preserve scoped rules rather than applying a global version replacement.

The [Updates feed](https://updates.midjourney.com/) and [Change Log](https://updates.midjourney.com/tag/changelog/) still require an access code. The [linked V9 announcement](https://www.midjourney.com/updates/version-9/) provides no readable article body through the available tool; the alternate Updates URL is inaccessible, and the [Niji blog](https://nijijourney.com/blog/) still has no readable article list. These announcement gaps do not invalidate current official feature documentation. V9 Draft details, profile reuse, `--exp` ranges, and old/new aspect-ratio workflow discrepancies remain scoped gaps. Latest check: 2026-12-14; last full verification remains 2026-11-09.
