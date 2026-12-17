---
name: generative-slide-deck
description: 设计或修改视觉 Overview，或依据已采用的视觉规范制作、改稿 HTML 演示页与课件。支持 Image First 与原生 HTML/CSS/SVG 分工，不制作 PPTX。
metadata:
  version: "0.10.1"
---

# Generative Slide Deck

需要示例时使用用户提供的课件或素材。按当前内容建立视觉结构，不依赖外部示例库。

This skill has two usable stages: **design or refine an Overview**, and **produce or revise HTML presentation pages/courseware from an adopted Overview**. Use either stage independently or carry the adopted first-stage output into the second. Existing adopted direction goes straight to HTML production; an Overview-only request ends with that deliverable. The production output is HTML with its required resources. PPT/PPTX creation, assembly and conversion are outside this skill's scope.


## Choose the entry point

- To establish or explicitly revise art direction, read [Overview workflow](references/overview-workflow.md), including its guidance for compact visual standards and Image First-to-HTML reconstruction.
- To produce or revise HTML presentation pages/courseware from an adopted Overview or authoritative visual specification, read [HTML production workflow](references/production-workflow.md). Do not restart settled art direction.
- For both, carry the adopted first-part output directly into the second.

The current user's requirements and project authority determine visual direction. Resolve that project's adopted Overview or visual specification; an optional Positive case never fills in as its visual authority automatically. **When learning the applicable Overview, read its HTML/CSS first where available** to understand element structure, layout rules and visual construction; then consult the matching rendered pages to check the visible effect. This source-first rule applies to the selected project reference, not to mandatory study of the six-page case for every HTML task. Follow [project Overview inheritance](references/overview-workflow.md#inherit-a-projects-overview). Image-only study must not replace reading supplied source; color and background alone do not constitute inheritance.


Post Design Ultra is optional support for design judgment and reference selection, not a required dependency. Do not copy its library or let it override approved decisions. Execution uses the authorized image-generation tool and HTML/CSS/SVG authoring, rendering and playback capabilities. If a tool is unavailable, deliver the usable authorized output and state the execution or verification limitation; do not silently change the format.

Keep the Overview compact: often two pages suffice; expand toward four or five only when useful, with five as the normal ceiling unless the user requests more. Establish visual intent through Image First, then rebuild suitable content and specifications in HTML while retaining generated artistic titles, material effects and integrated scene lighting. Existing adopted artwork supplies the visual authority without another generation round.

For an Overview intended for screen playback or projection, use presentation-page logic and the audience's viewing distance to determine density and type scale. HTML is the implementation medium; detailed specifications can accompany the pages without crowding the projected composition. Follow [HTML Overview reconstruction](references/overview-html.md).

## Preserve intent

Approved copy, structure, contracts, asset mapping and interactions remain authoritative. Use one compact current baseline, which may be an existing record: adopted visual authority, current requirements, permitted revision changes, superseded items and generation/assembly responsibilities. Do not create redundant contract systems.

Identify what may change and inherit everything else. References, proposals, user adoption and technical verification are different states. Retrieving incomplete history does not invalidate a later adoption. Ask only about a real unresolved execution conflict.

Preserve the production route across handoffs. Do not replace visuals assigned to generation with native gradients, masks, reference crops or code-built artwork merely for speed or editability. A generic packaging skill does not supersede this workflow. An alternative route needs an explicit scope decision.

Apply later user-authorized changes to that division of work; preserving intent does not freeze an obsolete route. The HTML production workflow supports reusable backgrounds with native HTML content, and background-plus-artistic-title generation when that treatment is needed. Choose within the project's actual authorization.

For borders and frames around supplied assets, default to excluding them from Image First: reserve space, place the actual asset, then fit its native HTML/CSS/SVG frame. Apply this division to the prompt and any positioning reference before dispatch; broad wording about generating panels, cards or glass must not reintroduce asset frames. Keep artistic titles and other assigned artwork on the authorized generation route; explicit user-assigned frame generation remains a scoped exception. See [asset framing](references/overview-html.md#fit-frames-to-actual-assets).

The Overview unifies visual language, not page layouts. Design each page around its information relationships. Reuse style parameters and implementation capabilities without defaulting to a few templates that force content into fixed compositions.

## Generation authorization

- Prompt-only/user-run request: provide the complete prompt; do not generate.
- Authorized tool execution: use the chosen provider, including UpDream when requested and available. Do not require copying prompts or repeat permission already given.
- Separate execution task: follow explicit delegation authority. Read-only access does not authorize messaging or waking other tasks.

Before dispatch specify deliverable, count, actual reference inputs and downstream assembly owner. Retain a minimal job/output record to prevent duplicate paid requests. Check uncertain in-flight jobs before resubmitting. Do not regenerate for deterministic placement changes. When the same failure repeats unchanged, diagnose or report the blocker rather than retrying indefinitely.

For a new visual direction, deliver one representative sample and wait for the user's approval before expanding, unless the user explicitly authorizes the full batch. Continue an adopted direction without restarting the style test.

## Complete prompts

Use [page prompt format](references/page-prompt-format.md). Include all current requirements and exact approved visible copy. Prompts must work without local paths, internal project names or historical dialogue. Name reference images by actual upload order and their limited roles. Their brands, people, wording and data are not new content unless required.

For every generated asset, including a local change or retry, write the complete brief for a fresh job. Use only the authorized original references for their assigned purposes. Do not continue an edit job, use an earlier result as a base or inpaint it. Preserve approved content and remove conflicting reference constraints when redesigning an element. Native layout changes stay in their assigned layers.

## Efficient progress and delivery

Work on the smallest useful unit or agreed stage. Keep trial candidates separate from current adopted artwork and HTML deliverables. Make one necessary whole-page visual check, correct obvious crowding or imbalance, then present the candidate. Do not repeat whole-project scans, archives, renders and record rewrites for each adjustment.

If the user requires image approval before HTML assembly, complete and present that image batch first, then assemble after adoption. Use actual page previews and the HTML itself to show progress. Stage cadence, cumulative versus separate HTML packages and continuation authority follow the actual agreement.

Report truthful states: prompt ready, generated, adopted, packaged, checked. A rejected or rolled-back sample supplies lessons, not successful acceptance evidence. Deliver the agreed artifact and scope with specific unresolved issues.
