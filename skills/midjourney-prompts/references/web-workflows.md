# Midjourney web and Alpha workflows

Official feature-page check: **2026-12-21**. Last full weekly verification: **2026-11-09**. The Updates feed still requires an access code. Some feature pages show the older layout. Keep earlier Alpha observations scoped to that interface. Check actual controls when they affect a job, [current-model.md](current-model.md) for compatibility and [SKILL.md](../SKILL.md) for authorization.

## Current web layout

The updated [Creating on Web](https://docs.midjourney.com/hc/en-us/articles/33390732264589-Creating-on-Web) places Image, Attachments, Styles, Personalization, and Settings menus below the Imagine bar. Image holds ratio/resolution; Settings holds model, GPU speed, Raw, Chaos, Weird, and Stealth. Parameter displays can use values or percentages: read the effective control rather than assuming a percentage is a raw parameter value.

V9 Live Preview updates with text/settings, is approximate, and is unavailable with attached images or seeds. Ctrl/Cmd+Enter submits while retaining prompt text. Neither previewing nor rewriting a prompt authorizes generation.

- For V8.X/V9, [Inspiration images](https://docs.midjourney.com/hc/en-us/articles/32040250122381-Inspiration-Images) replace the old “Image Prompts” label. Attachments default to **Edit with prompt**. Choose **Use for inspiration** for composition/content guidance. For [V7 Omni](https://docs.midjourney.com/hc/en-us/articles/36285124473997-Omni-Reference), the documented default is inspiration and **Use subject** selects Omni. Inspect the actual model and role. Uploading alone grants no editing permission.
- The [Styles menu](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference) accepts image references and numerical codes. Library styles can display names instead of numbers; right-click the thumbnail and choose **Copy Style code** when a numerical code is needed. The per-style slider sets its contribution; the bottom Style weight sets overall influence.
- The [Personalization menu](https://docs.midjourney.com/hc/en-us/articles/32433330574221-Personalization) blends profiles with individual sliders and uses Stylize for their combined influence. With no profile or parameter selected, the base Midjourney style applies. Bare `--p` in V8.X/V9 selects the most recently created compatible profile. Check the specific code when matching a previous job.
- [Moodboards](https://docs.midjourney.com/hc/en-us/articles/39193335040013-Moodboards) are selected in Styles in the new interface. Their influence uses Stylize, not Style weight.

## Earlier Alpha defaults and reference controls

These are dated Alpha observations, not a substitute for the new menus above.

- Alpha folder pills persist across sessions as of the 10/7 changelog. Folder defaults, including a pinned `--exp`, can affect the job even if the user does not type parameters. Inspect effective settings before deduplicating prompt parameters.
- Alpha Live Style Previews use the prompt text, preserve prompt-bar settings on submission, and work with profiles and custom styles. Multiple srefs are grouped into one pill with thumbnails and a hover list of codes.
- Dragging a source into the prompt bar offers a Reference style choice. Distinguish Image Prompt, Style Reference, and Edit Model attachment rather than treating all uploads as equivalent.
- The 10/7 Alpha warning says `--tile` is incompatible with an attached image. Production documentation explicitly excludes Edit Model plus `--tile` but does not clarify every image-attachment role; do not infer a universal ban on Image Prompts from this warning.

## Editor routes, aspect ratio, and resolution

- V8.X inpainting, outpainting, and Retexture route through the Edit Model. V9 also routes edits through V8.2; the Version chart marks its older Editor UI replaced. Historical Alpha support for V8.1/V8.2 edit types and HD canvases does not establish identical controls in every new interface.
- The 9/24 update improves preservation of unselected pixels during targeted inpainting/outpainting. Asset revisions still require complete new-generation jobs under SKILL.md; model editing capability does not override that boundary.
- Alpha's 10/1 note concerns a canvas edit retaining the base ratio despite a stray `--ar`. For a new reference composition, the first **Edit** attachment supplies the ratio, even if the account default differs. An intentional ratio selection in Image or `--ar` overrides it. Check which operation is active.
- Legacy Vary Region documentation describes a V6.1/SD path, while V8.X Edit Model supports `--hd`; verify the actual path and output resolution instead of combining legacy and current rules.

## Draft, Thinking, and upscaling

- V9 enables Thinking through `--thinking` or the Image menu. V8.2 uses the Rerun (Thinking) action, including for edited images. The current [Modifying Your Creations](https://docs.midjourney.com/hc/en-us/articles/33329329805581-Modifying-Your-Creations) article confirms that V8.2 behavior; the earlier 10/8 announcement remains historical, not a limit on today's V9 mode. Do not automatically rerun a result after a prompt-only request.
- [Resolution](https://docs.midjourney.com/hc/en-us/articles/35577175650957-Resolution) replaces the old Draft/Conversational article. The new web UI has retired Conversational mode. Image → Resolution persists across prompts. On V9, `--draft`, `--sd` and `--hd` also switch that menu. Check it again after exploring in Draft. Discord excludes Draft on V8.X and V9. V8.X web support differs between official pages, so check the actual interface.
- V9 Draft creates 24 images. Standard Rerun repeats the Draft batch. Thinking Rerun yields four SD images. Vary and Change style follow the chosen resolution, falling back to SD if Draft is selected. Remix opens in Draft until changed. Draft Upscale regenerates in HD. Draft has no Pan, Zoom or Run batch as HD.
- Edits via the Edit Model prompt box follow the source resolution. Draft and SD yield SD, HD stays HD. For an SD batch, **Run batch as HD** uses the same seed to generate four new images with possible differences. These are capabilities only. The complete-asset regeneration rule in SKILL.md still applies.
- The [4K upscale action](https://docs.midjourney.com/hc/en-us/articles/32804058614669-Upscalers) enlarges an individual V8.X/V9 SD or HD result. There is no documented `--4k` flag. Dimensions vary with ratio. See current-model.md for GPU costs.

## Style Creator

- The web-only Style Creator supports versions 7 and later. Check the active version and parameters before reusing an older prompt. The current page no longer establishes V7 as the only preview model. Each preview set consumes GPU time. `--draft` can reduce usage where supported. The prompt illustrates the selected style, while choices among sample images guide the style itself.
- Starting with an existing style code adds a second code rather than merging or replacing it. Retain both to reproduce that preview's combination. Ending a session prevents reopening it; its previews and codes remain on Create. This tool does not directly convert an uploaded reference into a numeric code.

## Collaboration and visibility

- Alpha shared folders support Viewers, Collaborators, username invitations, link viewing, and optional member-wide contributions. Images remain in the creator's own history.
- Private folder access does not make non-Stealth images private from Explore or profiles. Respect the requested sharing scope before using collaboration controls.
- The Editor page's explicit V8.X section says Edit Model results, including those based on external images, automatically enter Create/Organize and are visible to other members unless Stealth is enabled. Its V7-and-earlier section gives different external-image/layer privacy behavior; the generic earlier note about upscaling does not override the version-specific section. This concerns generated results, not a claim that original upload files are published.
- Stealth requires Pro/Mega and does not hide work posted in public Discord channels. Changing the default is prospective; existing public results need an explicit visibility change. Do not change account settings or image visibility during prompt research.
- Persistent edit history was future work in the historical 10/7 changelog. That forecast does not prove either present availability or continued absence; verify the current interface if the task depends on it.

## Official sources

- [Version](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version), [Creating on Web](https://docs.midjourney.com/hc/en-us/articles/33390732264589-Creating-on-Web), [Modifying Your Creations](https://docs.midjourney.com/hc/en-us/articles/33329329805581-Modifying-Your-Creations), and [Upscalers](https://docs.midjourney.com/hc/en-us/articles/32804058614669-Upscalers)
- [Style Creator](https://docs.midjourney.com/hc/en-us/articles/41308374558221-Style-Creator) and [Stealth Mode](https://docs.midjourney.com/hc/en-us/articles/32019750070669-Stealth-Mode)

- [Testing Thinking Mode, 10/8](https://updates.midjourney.com/testing-thinking-mode/)

- [10/7 Alpha changelog](https://updates.midjourney.com/alpha-changelog-10-7-26/)
- [10/1 Alpha changelog](https://updates.midjourney.com/alpha-changelog-10-1-26/)
- [9/23 Alpha changelog](https://updates.midjourney.com/alpha-changelog-9-23-26/)
- [Edit update, 9/24](https://updates.midjourney.com/edit-updates-thumbnail-previews-and-more/)
- [9/16 Alpha changelog](https://updates.midjourney.com/alpha-changelog-9-16-26/)
- [Editor](https://docs.midjourney.com/hc/en-us/articles/32764383466893-Editor), [Edit Model](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model), and [Resolution](https://docs.midjourney.com/hc/en-us/articles/35577175650957-Resolution)
