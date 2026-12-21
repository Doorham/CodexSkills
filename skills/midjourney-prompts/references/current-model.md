# Current Midjourney model and syntax

Last full weekly verification: **2026-11-09 (Asia/Shanghai)**.

Latest weekly check: **2026-12-21 (Asia/Shanghai)**. Official feature pages and GitHub reviewed. The official announcements could not be fully verified.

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
| Person, object, vehicle, or creature identity/reference composition in V8.X or V9 | V8.2 Edit Model | Up to four Edit references. Check their roles and the first Edit image’s ratio. |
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
- For horizontal repeats use `--tile x`, for vertical repeats `--tile y`, and for both axes `--tile`. [Tile](https://docs.midjourney.com/hc/en-us/articles/32197978340109-Tile) explicitly covers V8.X and later for one-axis tiling, although Version highlights it under V9. The Edit Model excludes tiling.
- The [Prompt Basics](https://docs.midjourney.com/hc/en-us/articles/32023408776205-Prompt-Basics) web text threshold is 4,096 characters for V9 versus 1,024 for V8.X, above which text is shortened/reworded. These platform thresholds do not change this Skill's user-set **English 1000 / Chinese or mixed 500** hard limits.
- V9 Draft is a web resolution choice. The [Resolution page](https://docs.midjourney.com/hc/en-us/articles/35577175650957-Resolution) also confirms that Conversational mode is no longer available in the new UI.

Source for V9 feature support: [Version](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version).

### Resolution and GPU cost

For V9, [Resolution](https://docs.midjourney.com/hc/en-us/articles/35577175650957-Resolution) documents three web choices. Draft (`--draft`) produces 24 images, 512×512 at 1:1 or about 624×352 at 16:9. Standard (`--sd`, default) and HD (`--hd`) each produce four, 1024×1024 and 2048×2048 respectively at 1:1. In Discord use SD or HD. V8.X and V9 Draft are unavailable there. See [web-workflows.md](web-workflows.md) for follow-up actions.

For V8.X/V9 SD and HD results, 4K replaces Subtle/Creative and produces 4096×4096 at 1:1. Dimensions depend on ratio, with a 16:9 example of 5824×3264 and slight variations possible. Draft Upscale regenerates at HD. See [Upscalers](https://docs.midjourney.com/hc/en-us/articles/32804058614669-Upscalers) and [Image Size](https://docs.midjourney.com/hc/en-us/articles/33329374594957-Image-Size-Resolution).

The updated [GPU Speed cost table](https://docs.midjourney.com/hc/en-us/articles/32016412137741-GPU-Speed-Fast-Relax-Turbo) lists approximate GPU minutes:

| Job | GPU minutes |
|---|---:|
| V9 SD / HD | 1 / 2 |
| V9 Thinking prompt SD / HD | 2.5 / 3.5 |
| V9 variation / Draft | 1 / 0.5 |
| V9 4K upscale | 2.5 |
| V8.2 Edit Model SD / HD | 1 / 2.3 |
| V8.2 Thinking rerun SD / HD | 1.5 / 2 |

GPU minutes measure usage. Elapsed time varies. The Version chart separately lists 1.3 minutes for V8.X base HD. Keep V9 Thinking generation, V8.2 Thinking reruns and Edit Model costs distinct.

### Restrictions and scoped legacy evidence

- V9/V8.X do not support `--q`, multi-prompt separators/weights such as `::2`, Omni `--oref`/`--ow`, or Turbo. Character `--cref`/`--cw` is a V6 workflow. Niji is a separate route, not an extra V9/V8 parameter stack.
- V8.2 Edit Model accepts up to four references and supports Inspiration images, Style References, Moodboards, Personalization, Raw, and `--hd`. It excludes `--tile`, and its results do not support Remix; the general Remix chart does not override this scoped restriction.
- [Resolution](https://docs.midjourney.com/hc/en-us/articles/35577175650957-Resolution) describes Draft for V7 and later, but Version still excludes V8.X Draft. For V8.X web, verify the selected model and available controls. [Legacy Features](https://docs.midjourney.com/hc/en-us/articles/33329788681101-Legacy-Features) describes V7 Draft separately with four images at half cost and an Enhance action.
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

For reference-based new generation, the first Edit image sets the ratio by default. The Image menu or an intentional `--ar` can change it. The account default ratio does not automatically apply. Existing canvas editing and alpha safeguards are separate workflows; see [web-workflows.md](web-workflows.md) when those controls matter.

In the web Attachments menu, choose `Edit with prompt`. The Edit Model article now explicitly covers V8.X and V9 and documents Discord `--edit URL1 URL2 ...` with space-separated image URLs. It permits direct instructions such as combining elements or changing viewpoint. Describe the complete intended result for a new reference composition. For an authorized edit of an existing image in the Edit prompt box, describe the change.

The Edit Model supports Style References, Moodboards, Personalization, Inspiration images, `--raw` and `--hd`. It excludes `--tile` and its results currently exclude Remix. Style References and Moodboards may need reinforcing style language in the text prompt. As of the 2026-09-24 quality update, targeted inpainting and outpainting preserve unselected pixels more strictly, which makes repeated authorized local edits less destructive.

Reference selection and authorization follow SKILL.md. Model capability is not permission to further edit a generated result.

The Editor's version-specific visibility section says V8.X Edit Model results enter Create/Organize and are visible to other members unless Stealth is enabled, including results made from external images. Do not carry V7's external-image privacy behavior into V8.X; see [web-workflows.md](web-workflows.md).

Official source: [Edit Model](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model)

### Inspiration images (formerly Image Prompts)

Use for content, composition, and color inspiration in a brand-new image. In Discord, image URLs precede the text prompt. Describe the complete final image rather than editing instructions. In the new Attachments menu, images default to `Edit with prompt`; switch to `Use for inspiration` when that is the intended role. The official crop suggestion does not authorize altering supplied originals.

An image-only job needs at least two images; one image needs text. The older Image Prompt article prohibited Stylize/Weird without text, but the renamed article no longer states that restriction. Its current V9 applicability is unverified; use text when those controls matter rather than inventing a V9 ban.

Official source: [Inspiration Images](https://docs.midjourney.com/hc/en-us/articles/32040250122381-Inspiration-Images)

### Style Reference

Use for colors, medium, textures, lighting, and overall visual treatment, not subject identity. Keep the text prompt focused on content and avoid style terms that fight the reference. Multiple style references may be individually weighted in Discord. `--sw` is not compatible with Moodboards.

Use `--sref random` for discovery. It resolves to a numeric code. With permutations, repeats or supported V8.X/V9 Draft jobs, each image gets its own code. Capture the selected image’s code for reuse. For V7 image Style References, `--sv 6` is the default and `--sv 4` selects pre-June-2025 behavior. Do not add `--sv` to V8.X/V9 without current official confirmation.

An uploaded image cannot be converted directly into a numeric style code. The web-only [Style Creator](https://docs.midjourney.com/hc/en-us/articles/41308374558221-Style-Creator) creates codes through style selection. It supports versions 7 and later. Check the effective version before transferring parameters. See [web-workflows.md](web-workflows.md) for previews and code stacking.

Official source: [Style Reference](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference)

### Personalization and Moodboards

Use Personalization for learned taste and Moodboards for a broader curated aesthetic direction. Moodboard influence is adjusted with `--s`, not `--sw`.

V6, V7 and Niji 6–8 have Global Profiles. V8.X and V9 have none. A bare `--p` uses the most recently created profile for or compatible with the selected version. With no profile selected on the web and no personalization parameter, the Midjourney base style applies. Verify individual profiles before crossing versions. Earlier documentation allowed Global V7 with V8.1/V8.2 and excluded additional V8 profiles in V7. The current page does not enumerate all cross-version pairings.

For a profile or moodboard, `--p` followed by its ID requests the latest revision and resolves to a code on submission. For an earlier revision use the specific code from that job. Moodboards exclude `--sw` and `--sv`.

Official sources: [Personalization](https://docs.midjourney.com/hc/en-us/articles/32433330574221-Personalization) and [Moodboards](https://docs.midjourney.com/hc/en-us/articles/39193335040013-Moodboards)

### Omni Reference

V7 only. Use one image and a clear text prompt. Choose **Use subject** under Attachments on the web, or `--oref URL` in Discord. `--ow` runs from 1 to 1000, default 100. Official guidance suggests staying below 400 unless Stylize is very high. Omni excludes Draft and `--q 4`. Keep V8.X/V9 on the Edit Model route and Niji 8 on its own model.

Official source: [Omni Reference](https://docs.midjourney.com/hc/en-us/articles/36285124473997-Omni-Reference)

## Text in images

Put the desired words inside double quotation marks. Short Latin-alphabet words or phrases are most reliable. If lettering drifts in a new-generation brief, try Raw or lower Stylize in a complete regeneration prompt. For asset production, regenerate the complete asset in a new job. Outside asset production, further editing requires the user's explicit request to work on their edited image, as specified in SKILL.md.

Official source: [Text Generation](https://docs.midjourney.com/hc/en-us/articles/32502277092109-Text-Generation)

## 2026-12-21 verification note

Checked Version, Parameter List, Prompt Basics, Resolution, GPU Speed, Image Size, Upscalers, Aspect Ratio, Creating on Web, Modifying Your Creations, Edit Model, Editor, Remix, Inspiration, Style and Omni references, Personalization, Moodboards, Style Creator, Text Generation, No, Tile, Stylize, Chaos, Weird, Seeds, Raw, Quality, Legacy Features and Stealth.

V9 remains the default. The revised Resolution, GPU Speed and Personalization pages settle V9 Draft behavior, Thinking cost and bare `--p`. Updated Edit Model, Style Creator and Tile pages clarify version scope. V8.X web Draft remains disputed. Exact V9 profile pairings and the V8.X/V9 `--exp` range remain unverified.

The [Updates feed](https://updates.midjourney.com/) and [Change Log](https://updates.midjourney.com/tag/changelog/) still require an access code. The [public updates page](https://www.midjourney.com/updates), [V9 announcement](https://www.midjourney.com/updates/version-9) and [Niji blog](https://nijijourney.com/blog/) returned no readable article text in this check. The latest check is partial. Keep the last full verification date above.
