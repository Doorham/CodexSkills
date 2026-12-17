# HTML Overview reconstruction

Use after establishing or inheriting the visual authority. Rebuild the parts assigned to HTML and retain generated artwork where it carries the approved effect. A screenshot trace is not a license to replace every element with code. This reference covers Overview construction and shared HTML visual techniques; downstream HTML presentation production follows the [production workflow](production-workflow.md).

## Decide the element responsibilities

| Element | Intended treatment |
| --- | --- |
| Artistic headline with custom letterforms, complex glass/metal surfaces or scene-coupled reflections | Keep Image First artwork; generate title and background together when required. Do not substitute plain styled text merely for editability. |
| Background, key visual and integrated material/light relationships | Keep the generated image in its agreed geometry, preserving useful empty areas for native content. |
| Ordinary headings, body text, captions, annotations and numeric specifications | Rebuild as native HTML text with the approved copy and typographic relationships. |
| Swatches, simple rules, spacing guides and deterministic diagrams | Use HTML/CSS or SVG where assigned and visually adequate. |
| Supplied photos, screenshots and brand marks | Place original assets with the agreed fit and treatment; retain their identity and proportions. |
| Borders, avatar rings and backing frames around supplied assets | Prefer native HTML/CSS/SVG fitted to the actual placed asset; preserve the agreed visual finish. |

Decide this mapping before generation so native content areas are reserved cleanly. When an existing study includes text to be rebuilt, do not overlay duplicate text or automatically erase it with masks/reference crops. Use the appropriate approved base asset, or make a fresh generation within existing authorization and permitted inputs. Do not add old candidates as references without authorization.

Organize native content against this round's actual generated title and whitespace. Reusing an old DOM unchanged can crowd a new title even when its former coordinates fitted. If the generated title itself is wrong, correct that assigned layer within the authorized route; moving an HTML rule or reverting to an old code-only study does not repair the artwork.

## Fit frames to actual assets

For frames that surround supplied photos, screenshots, avatars or other original assets, the asset is the geometric authority. Prefer HTML/CSS/SVG for the frame's outline, border thickness, corner radius, glass backing and glow where these effects can reproduce the agreed finish. Image First can carry the assigned title, scene and artistic effects while leaving usable space for native framing. Generating an empty frame without the actual asset does not establish a correct aspect ratio or fit, even when a positioning reference requests exact dimensions.

Before dispatch, reconcile the prompt, positioning guide and chosen reference roles with this division. Wording such as "generate all glass cards, panels and frames together" must not include native asset borders, avatar rings or fitted backing frames. For those elements request usable space without a finished frame, and keep positioning outlines explicitly non-rendering guides. Decorative scene structures retain their own assignment. After the actual asset is placed, create its frame and check the combined result; do not treat a generated empty frame as an adopted geometric constraint.

Determine the source dimensions and agreed fit first, place the image, then derive the frame from its rendered bounds. A surrounding panel may have intentional padding; the asset's own frame should follow its visible edge. With `contain`, size that frame to the contained image rather than to a larger slot that creates accidental black bands. For an agreed circle crop, align the avatar, crop and ring in one wrapper with the same center and diameter; use proportional scale and an intentional crop position. Do not stretch an image or crop away required content merely to fill a guessed generated frame.

Carry the selected frame style through the native implementation and check the actual image/frame alignment. Material references guide the finish, not a fixed box for every asset. This preference concerns presentation framing around externally placed assets; it does not remove frames or architectural edges belonging to an illustrated scene. If the user explicitly assigns an asset frame to generation, use the actual asset or its verified geometry and inspect the result before assembly.

## Make HTML read like a designed presentation

- For screen playback or projection, compose for viewers across the room. Give each page a clear focus, a short reading sequence, large meaningful text and sufficiently large examples. Judge visible glyph size and contrast at a reduced whole-page view; a CSS pixel value alone does not prove distant readability. Tiny type is reserved for dispensable navigation or metadata, never an essential subtitle or explanation.
- Preserve presentation-page logic in both the visual hierarchy and information density. Remove unnecessary English section labels, small repeated annotations and dense parallel columns when they turn the Overview into a close-reading website. Keep the agreed content and visual system; move detailed color codes, implementation values and source notes to a companion specification when they are unnecessary on the projected page. Do not make the audience scroll, expand panels or inspect small web components to understand a page.
- Compose each page on an explicit presentation canvas with its agreed aspect ratio, margins and reading path. Preview scaling should scale the composition uniformly; responsive behavior must not unexpectedly rearrange a fixed export page.
- Load the intended Chinese and Latin fonts and applicable weights. Set explicit sizes, line heights, letter spacing, paragraph gaps and line widths. Account for mixed scripts, numbers and punctuation; do not trust browser defaults or unverified font fallback.
- Place text as purposeful composition blocks. Choose line breaks and column widths for meaning and balance. Preserve title/body/caption contrast and optical alignment; avoid shrinking all text to fit or turning the page into repeated website cards and form controls.
- Give text sufficient room and contrast against the retained artwork. Preserve intentional whitespace, nearby image scale and the approved rhythm. A one-line art title cannot silently become two lines during reconstruction.
- Use CSS/SVG effects only when they reproduce the assigned result adequately. Keep decorative light separate from the readable letter face when appropriate. Complexity beyond the demonstrated implementation remains Image First artwork; do not label an approximation as equivalent.
- Keep simple reusable style values for color, typography and spacing. These improve consistent implementation without forcing all pages into the same layout.

For a detailed background, use geometric backing, fine edges, translucent panels or selective background blur where they preserve the agreed visual language and improve reading. Scope those effects to the background; original photos, screenshots and brand assets retain their agreed color, sharpness and proportions.

## Optical alignment and text space

Transparent padding, mixed scripts and combined wordmarks can make equal bounding boxes look uneven. Align the visible glyph or logo mass while retaining approved proportions and optical sizes. Use a small placement correction before changing the asset itself.

For multiline explanations, use the actual free space between the example's lower edge and the module's lower edge. Include the full line heights and intentional gaps; when a fixed text zone is too shallow, adjust the zone or layout within the permitted scope instead of automatically reducing approved type sizes.

For measurable vertical corrections, wait for fonts, use Canvas `measureText()` with the rendered font's `actualBoundingBoxAscent` and `actualBoundingBoxDescent`, and locate the native baseline with a zero-size inline marker. Convert measurements into the slide's coordinate scale. For multiple lines, take the union of the visible line bounds and compare its center with the usable text zone. Account for CSS transforms and mixed font runs rather than applying single-font metrics blindly. Treat the correction as an estimate and inspect the resulting page; no universal offset or this example's dimensions belong in the style system.

## Inspect the actual composition

Before preview/export, wait for fonts and images to load and render at the agreed canvas dimensions. Examine the actual full page for wrong fonts, unintended wrapping, clipping, overlaps and crowding, then compare hierarchy, material, lighting and visual guidance with the adopted reference. Successful text, structure or browser rendering checks alone do not prove design fidelity.

For a playback Overview, also inspect a reduced whole-page preview for readable principal text, useful example scale and a simple reading path. A browser fit check proves the page fits the viewport, not that distant viewers can read it. Report actual classroom-distance validation only when it was performed. Keep controls outside the composition or unobtrusive during playback. If delivering a PDF, verify its actual rendered pages rather than assuming the HTML preview guarantees the export.

Fix a visible mismatch in the candidate before delivery. For a small adjustment, change the relevant element and make one focused preview; do not restart the design study or run a whole-project audit. Where user approval is required before packaging, show the candidate and retain that gate despite deadline pressure.

Deliver the agreed HTML and required resources, with previews or static exports only when requested. Keep generated image resolution and aspect ratio, disclose the real generation/reconstruction split, and preserve adoption status. The source files and preview must describe the same current candidate.

For a reusable Overview reference package, retain discoverable, working page HTML/CSS and required assets alongside its adopted page images. If the player embeds page sources, expose readable standalone pages or a clear extraction entry rather than leaving the layout implementation hidden. Map page images to the matching source in a compact package entry; explain which generated and native parts each demonstrates. Preserve the adopted player and artwork. Source access supports learning layout logic and implementation, not a fixed-template catalog or a guarantee that an image model will reproduce exact geometry.

## Embedded-player inspection helper

For players that store page HTML in line-start JavaScript declarations containing literal JSON arrays, [extract-player-pages.cjs](../scripts/extract-player-pages.cjs) can inspect or extract those pages without executing their code:

```sh
node scripts/extract-player-pages.cjs --input path/to/player.html
node scripts/extract-player-pages.cjs --input path/to/player.html --out path/to/new-inspection-directory
```

It defaults to `sources` and `sourceNames`; use `--sources NAME` and `--names NAME` for other identifiers. It balances array brackets while respecting quoted strings and escapes, then uses `JSON.parse`. A lazy array regex can stop at `=[];` inside a page's own script. Unsupported declarations, mismatched names and unsafe filenames fail explicitly; an existing output directory is never overwritten. Extracted HTML is for inspection or further assembly: the helper does not copy resources, render pages or establish visual acceptance. Use the player's own loader for other source formats.
