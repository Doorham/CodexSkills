# Part 2 — Produce HTML presentations from an adopted Overview

Create or revise the authorized HTML page, chapter or player and its required resources. This stage can be used directly with an existing adopted Overview; it does not require making another Overview or completing the whole project. Preserve the project's existing HTML entry, page structure and playback behavior when revising it.

## Start with the current page

Resolve the project's adopted Overview through [project Overview inheritance](overview-workflow.md#inherit-a-projects-overview), then read only the applicable rules, page/source examples, current page requirements and mapped assets. **Prioritize reading the relevant HTML/CSS before the page images** when source is available: understand the layout and component construction, then use the matching render to verify its visible effect. Do not inherit only a background or palette. Check content readiness separately from asset readiness. Missing source parameters do not make finished supplied assets missing; do not regenerate them without authorization.

Verify source identity before placement: account, platform, version, intended page and approved selection. A hash proves copying integrity, not correct selection. A partial demonstration is not a completed page; do not omit required content or invent missing data.

Use the agreed route:
1. Whole-page generation carries the visible page.
2. A generated baseplate reserves space for exact original assets and interactive objects assembled afterward.
3. A reusable background supplies atmosphere; native HTML/CSS/SVG carries the page's independently designed content and effects.
4. For a special artistic title, generate the background and that title together; assemble the remaining content and effects in HTML as agreed.

Preserve the assigned generated artwork/text. Use native text/shapes only where the division of work calls for them. Deadlines justify smaller trials and focused checks, not unauthorized substitution of generic templates.

Routes 3 and 4 can form one user-authorized strategy: ordinary pages use the reusable background, while pages needing a special artistic title use background-plus-title generation. This is an available approach, not a compulsory replacement for routes 1 and 2. When the user specifies joint generation, the deliverable is one image containing both title and background; a separately generated transparent title overlaid later does not fulfill that instruction. Preserve the intended native content areas without generating substitute text or assets in them.

Design each page's hierarchy, composition and reading path before encoding object positions. A reusable background does not imply reusable content layout; do not promise template-filling throughput for work that still requires per-page design.

For a request to bring text layout into the adopted art direction, address hierarchy, reading composition, line breaks and applicable color, material and backing within the allowed scope. Readability and importance are separate decisions: supporting copy may need better contrast without becoming a dominant headline or full panel. A request limited to position or alignment retains that narrower scope.

Use [visual information gradient](visual-information-gradient.md) when designing or reviewing that hierarchy: identify the intended first recognition, supporting reading steps and useful ending. Review these relationships on the actual rendered page as well as in the design plan; technical fit alone cannot reveal attention competition or a misleading visual group.

## Produce and inspect

Write a complete prompt using the page prompt format. Resolve original aspect ratios and title/logo space before generating the baseplate. Inspect actual results for copy, hierarchy, visual continuity and usable slots. Keep candidates separate until adoption where required.

Adjust deterministic asset placement without regenerating usable artwork. Inspect full-page balance and breathing room: numerical alignment does not prove visual quality. Fix obvious clipping, squeezing and crowded titles before presenting.

For externally placed assets, reserve space in generation and leave their fitted borders, avatar rings and backing frames to native assembly by default. Check the complete prompt and positioning reference before dispatch so broad panel/material instructions do not bake these frames into the baseplate. Place the actual assets first, then derive their HTML/CSS/SVG frames from the rendered bounds. Preserve the source proportions and agreed frame finish; do not stretch or trim required content to fill a mismatched box. Follow [asset framing](overview-html.md#fit-frames-to-actual-assets) and [HTML composition](overview-html.md#make-html-read-like-a-designed-presentation).

## Reusable fills and shape-dependent effects

A reusable color field may supply a text fill, but highlights, bevels and reflections that describe a letter's surface must follow the actual glyph geometry. Do not bake arbitrary glass highlights into a generic fill and assume they will match different words. Apply glyph-dependent HTML/CSS/SVG effects only when assigned and visually adequate; retain generated artistic titles and scene-coupled effects on their authorized route. If a trial falls short, correct that assigned layer within authorization or propose a scoped change. Keep a useful experiment available without treating it as adopted production.

For backlit lettering, distinguish the visible letter face from light cast behind its silhouette. An outline or an unrelated oval glow does not reproduce that relationship. Use the fewest effect layers needed for the agreed result; duplicate text layers should remain synchronized when copy, position or font changes. Color choices and intensities follow the page specification, not this case's settings.

## Inherit manual edits

When the user supplies a hand-adjusted version, inherit the properties they intentionally changed. Restore previously agreed properties they explicitly identify as accidentally lost, such as color or backlight. Do not blindly copy every property or rebuild unaffected elements.

Transferring text placement requires internal vertical alignment, insets, paragraph spacing and visible line gaps as well as outer box coordinates. For optical alignment and distribution, use visible glyph/logo bounds rather than transparent image padding or equal center spacing alone. Keep approved optical logo sizes unless resizing is requested. Judge the resulting page visually, not only by numerical equality.

## Assemble the HTML and playback states

- Use the agreed logical canvas and aspect ratio. Scale the whole composition uniformly to the playback viewport; keep layout geometry independent of source-image pixel dimensions.
- Preserve source quality. For agreed 4K 16:9 output retain 3840 x 2160 source images and matching check renders where available; avoid silent downsampling.
- Preserve aspect ratio and transparency. Never stretch, squash or segment images to force a fit. Use agreed contain/crop behavior retaining required content, or correct layout/slot geometry.
- Keep original assets, clickable objects, animations and media independent where required. Package the actual HTML, styles/scripts and referenced images, fonts and media with working resource paths. Preserve an existing shared-assets structure; do not duplicate it per page or convert it into a giant embedded bundle merely for packaging convenience.
- Preserve page IDs, order/count and required interaction states. Retain agreed hover, click, return and reset behavior; a click sequence on one page must not become extra pages for convenience. Decorative effects must not capture intended input or introduce unrequested interaction delays.
- Deliver the agreed HTML entry and resources. Add static exports only when requested, using the agreed state; they do not preserve equivalent animation/video playback.

## Focused verification and delivery

Check only the changed page/stage for content, correct assets, proportions, overflow and readability. Preview the actual HTML with fonts and images loaded, rather than only its input image or a separately redrawn composition. Compare the full page against the adopted visual relationships; successful text or structure checks do not establish design fidelity. Test the affected interactions in the target playback environment when available. State unavailable rendering or untested playback honestly; resource checks or an offline SVG illustration do not prove browser appearance or interaction.

For a bounded adjustment, identify which layer owns the change. Adjust native spacing, effects or a supplied asset binding in the current authorized page. If the requested detail belongs to generated artwork, follow [the asset generation rules](../SKILL.md#complete-prompts) for that asset alone. Keep all unrelated layers and hand adjustments intact. Check the affected preview once and deliver promptly. Reuse established findings unless the change invalidates them or a new failure appears.

For a stage, check order and a contact sheet; open individual pages when a visible issue warrants it. Repeat only after relevant changes/failures. Respect any image-adoption-before-packaging rule and protect current HTML deliverables from unapproved candidates.

Deliver the agreed HTML entry and required resources, with requested previews, plus the scope and checks actually performed. Whole-project completion is not a prerequisite for using this workflow; one successful sample is not proof of unattended batch reliability.
