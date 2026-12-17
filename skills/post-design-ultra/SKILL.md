---
name: post-design-ultra
description: 仅在明确调用时，为海报、演示、PDF、界面及混合视觉作品做设计、改稿或审查。按内容选择设计、排版、制作与质检模块。 含原 base-svg-overlay 的底图保护与矢量叠排。
metadata:
  version: "1.0.0"
---

# Post Design Ultra

使用 Skill 中心安装时可自动取得已登记的上游参考库。项目示例、品牌资产和商业使用授权由使用者提供。

Use this skill as a composable design judgment library. Improve the artifact without forcing it into a single discipline. Treat “modern,” “high-end,” “clear,” and “human” as observable qualities—not as requests to add fashionable effects.

## First-use introduction — do this before anything else

Treat either of these as first use: this skill has just been installed and is being invoked for the first time, or its folder/ZIP has been provided to a conversation and the user asks the agent to read, learn, enable, or use it.

Before acknowledging readiness, answering a design question, or starting task work:

1. Read [README.md](README.md), especially “首次启用时必须先介绍的内容.”
2. Begin the response by presenting that capability introduction in the user's language. Preserve its concrete coverage of deliverables, design judgments, content judgment, and rendered-output QA; do not reduce it to a vague slogan.
3. Tell the user in plain language what they can provide next, such as an existing artifact, source materials, or a design brief.

Never respond only with “ready,” “installed,” “learned,” “enabled,” or an equivalent status acknowledgment. The purpose of the first response is to make a non-expert immediately understand what this skill is for. If the same message already contains a concrete task, give the introduction first and then continue with the task without asking the user to repeat it. Do not repeat the introduction in later turns unless asked.

## Select modules for design work

For a capability introduction alone, finish after the introduction. For a design task, read [references/capability-routing.md](references/capability-routing.md) first. Classify the task across independent facets: artifact, visual language, information form, interaction, delivery, and risk. Select every module supported by evidence; do not make the modes mutually exclusive.

Use [references/visual-judgment-core.md](references/visual-judgment-core.md). Then load only relevant modules:

- Every design, redesign, or implementation task: [references/design-contract-core.md](references/design-contract-core.md)
- Presentation, slide deck, PowerPoint, keynote, or HTML slides: [references/presentation-deck-core.md](references/presentation-deck-core.md) and [references/presentation-route-selection.md](references/presentation-route-selection.md)

- Visual concept, taste, or premium treatment: [references/art-direction.md](references/art-direction.md)
- Template-first work, sample selection, or built-in asset reuse: [references/template-reference-library.md](references/template-reference-library.md)
- Selecting, rewriting, or emphasizing information: [references/content-judgment.md](references/content-judgment.md)
- Photographs, artwork, generated images, crops, or image quality: [references/image-judgment.md](references/image-judgment.md)
- Font choice, text hierarchy, line breaks, or multilingual type: [references/typography-judgment.md](references/typography-judgment.md)
- Functional or decorative icons, symbols, arrows, or pictograms: [references/iconography-judgment.md](references/iconography-judgment.md)
- Poster-specific hierarchy and optical geometry: [references/design-system.md](references/design-system.md)
- Campaign, carousel, or coordinated series: [references/multi-poster-systems.md](references/multi-poster-systems.md)
- Brochure, report, handout, booklet, or multi-page PDF: [references/pdf-editorial-design.md](references/pdf-editorial-design.md)
- UI, app, web screen, product surface, or interface-like visual language: [references/interface-app-design.md](references/interface-app-design.md)
- Charts, dashboards, tables, metrics, or information graphics: [references/data-information-design.md](references/data-information-design.md)
- Accessibility, cognitive load, inclusive use, or consequential comprehension: [references/accessibility-human-factors.md](references/accessibility-human-factors.md)
- Fixed-canvas HTML/SVG composition or exact PNG/PDF/SVG export: [references/deterministic-workflow.md](references/deterministic-workflow.md)
- Supplied artwork must stay intact while formal copy is typeset precisely, or a request uses the legacy `base-svg-overlay` name: [references/protected-artwork-overlay.md](references/protected-artwork-overlay.md)
- Final rendered inspection or cross-format comparison: [references/visual-qa.md](references/visual-qa.md)
- External repository reuse or redistribution: [references/source-provenance.md](references/source-provenance.md)
- Skill release testing: [references/evaluation.md](references/evaluation.md)

Presentation routes load additional references only when relevant:

- Native editable PowerPoint: [references/presentation-native-editable.md](references/presentation-native-editable.md)
- Image-first visual deck: [references/presentation-image-first.md](references/presentation-image-first.md)
- Image/PDF/screenshot reconstruction: [references/presentation-reconstruction.md](references/presentation-reconstruction.md)
- Browser presentation or fixed HTML/SVG canvas: [references/presentation-html-canvas.md](references/presentation-html-canvas.md)
- Presentation validation: [references/presentation-qa.md](references/presentation-qa.md)
- Presales, proposal, consulting, or tender context: [references/presales-consulting-decks.md](references/presales-consulting-decks.md)
- Leadership review, stage review, or annotation-heavy handoff: [references/leadership-review-decks.md](references/leadership-review-decks.md)

An interface-styled poster should combine poster, interface, typography, iconography, and possibly data modules while excluding interaction rules that have no static counterpart. A cinematic landing page may combine interface, art direction, image, and poster-level focal hierarchy. Re-evaluate module selection after inspecting the actual artifact.

## Prefer a proven structure to a blank canvas

When the user has no approved reference, no established design system, or limited design experience, default to the built-in template and sample library instead of inventing a composition from scratch. Read [references/template-reference-library.md](references/template-reference-library.md), inspect a small set of candidates that match the medium and content structure, and select one primary structural family before composing.

Preserve the chosen template's grid logic, scale contrast, spacing rhythm, image zones, and density class while replacing its subject matter. A second reference may inform surface style, but do not splice several unrelated systems together. Adapt the structure when the real copy, language, aspect ratio, image availability, or accessibility needs do not fit; never shrink or distort content merely to imitate a sample.

If the user supplies an approved reference or brand system, it outranks the built-in library. Templates raise the quality floor but do not replace content judgment, factual verification, font checks, or rendered-output QA.

## Establish the brief before styling

Inventory the exact copy, language, audience, decision or task, viewing and interaction context, canvas or viewport, delivery formats, page or screen states, supplied artwork, protected image regions, brand constraints, mandatory data, evidence sources, contradictions, and missing information. Do not silently invent formal copy, dates, prices, credentials, URLs, proof, testimonials, statistics, UI behavior, or QR destinations.

Label information internally as supplied fact, verified fact, reasonable inference, subjective preference, unresolved conflict, or missing. A confident visual treatment does not upgrade an assumption into a fact. Verify current, high-stakes, or disputed claims with authoritative sources when the task requires factual accuracy.

If the user gives only a taste word such as “高级,” translate it into a concrete art-direction sentence covering composition, type character, palette, image treatment, and material behavior. Offer materially different directions only when the user needs to choose; otherwise select the direction that best supports the content and explain the choice briefly.

## Write the design contract before production

For a new design or substantial redesign, write a structured design contract before authoring. For a local correction, reuse the existing contract and update only the affected constraints; if none exists, record the relevant supplied facts and constraints without restarting unrelated planning. It must cover audience, desired action, locked information, information hierarchy, density limits, visual regions, assets, typography/color/prohibited treatments, outputs, and QA. Validate JSON contracts with `scripts/validate_contract.py` when practical.

For a new multi-page presentation or substantial deck redesign, also write one deck contract and one slide contract per page. Record each slide's editability priority in free text before production. For a local change, keep the adopted source, route and unaffected slides. Reuse available records and update only the affected constraints. For review alone, report findings without creating contracts or modifying the artifact. Do not invent or claim an external editability level system. After production, inspect the actual deliverable and report native text, native shapes, charts/tables, independent images, flat regions, and non-editable content.

Keep these two axes separate:

- rendering axis: PowerPoint-native objects versus HTML/CSS/SVG browser canvas;
- delivery-chain axis: direct native authoring versus image deck visual master followed by a separate editable reconstruction.

An HTML render is not automatically an editable PowerPoint, and an image-first dual deliverable is not the same as choosing the HTML branch.

## Design for a human decision

Identify what the reader or user should understand, feel, decide, and do. Rank content by human value rather than source-document or database order. Put the benefit, decision, or task before internal process language, replace avoidable jargon with concrete words, and keep official or legally sensitive wording exact.

Do not silently rewrite approved copy when the request is layout-only. When editing is authorized, preserve meaning, names, numbers, qualifications, and uncertainty. Flag claims that sound stronger than the evidence.

## Separate art generation from formal typesetting

- Choose the production route to match the deliverable: use deterministic HTML/SVG overlays for fixed-canvas artwork, native text and objects for editable presentations, and the documented image-first route when that is the agreed delivery method.
- In an image-first route, verify every required word and number. When artwork and lettering must be generated together, correct errors with a fresh full composition using only the authorized original references. Use a deterministic overlay or native reconstruction only where the agreed division of work allows it. Keep QR codes mechanically verifiable.
- Never claim generated lettering is accurate without checking it against the supplied copy.
- Preserve supplied artwork as an untouched source. When editing an authorized native layer, leave the other layers intact.

## Build a visible system

Define a small set of tokens for canvas or viewport, safe area, grid, spacing, type roles, accent hues, stroke language, corner behavior, image treatment, component behavior, and effects. Repeated pages or screens must share these tokens while varying only for a reason.

Lock the appropriate hierarchy before polishing: far-distance hierarchy for posters, sustained-reading hierarchy for documents, and task/state hierarchy for interfaces. Compress, rewrite, or relocate support copy before shrinking every level, but never remove a mandatory qualification or essential control because it is visually inconvenient.

## Verify both mechanics and perception

Run measurable checks appropriate to the medium: dimensions, overflow, canvas escape, missing glyphs, alignment relationships, component states, focus order, contrast, target size, font readiness, links, page count, and output format. Then inspect the rendered artifact at overview and full size or realistic viewport sizes. Code checks cannot judge truthfulness, comprehension, hierarchy, image damage, awkward line breaks, optical centering, usability, or whether the artifact actually feels resolved.

For a complete series review, create a contact sheet. For a local correction, verify the change and any dependent content or shared component. State the scope checked. For an interface, inspect critical states and responsive breakpoints together. Report only checks that were actually performed.

## Deliver editable sources

Deliver the requested artifact and retain an appropriate editable source. Keep temporary browser data and intermediate renders inside the authorized workspace or a verified temporary directory. Do not overwrite source artwork or mutate a live product unless the user authorized implementation.

For PowerPoint deliverables on Windows, prefer PowerPoint COM for final rendering only when it can run without attaching to or disturbing a user-open PowerPoint session. Use a timeout and clean up the automation process. Record a skipped COM render honestly; LibreOffice is only a fallback.
