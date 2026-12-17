# Source provenance and redistribution boundaries

Use this reference when applying mechanisms learned from external repositories or preparing this skill for distribution. Last checked: 2026-08-22.

For the isolated presentation integration research and its stricter non-copying rules, also read [internal-source-boundaries.md](internal-source-boundaries.md). Public examples remain `public-reference` unless an internal production approval record exists.

This skill vendors selected static templates, examples, previews, fonts, and SVG assets from explicitly licensed repositories under `assets/reference-library/`. It does not vendor or execute their application code, model weights, or restricted datasets. Each included source preserves its license and notices, and [template-reference-library.md](template-reference-library.md) defines how to select and adapt the material. A repository being public on GitHub does not by itself authorize redistribution.

## Vendored static reference library

The complete point-in-time source, commit, star-count, license, inclusion, and exclusion record lives at `assets/reference-library/SOURCES.md`.

- PPT Master: MIT; 21 complete examples, 86 layout SVGs, 33 chart SVGs, 6 table SVGs, style specifications, image-structure guides, previews, and selected Tabler/Phosphor icons. Brand template directories, brand-icon collections, sounds, and executable scripts are excluded.
- Presenton: Apache-2.0; eight template packages with thumbnails, JSON, images, SVGs, and fonts. Preserve its NOTICE and check embedded image/font rights for the intended publication.
- Shadcn UI: MIT; selected New York registry JSON and visual previews for mature UI blocks and states.
- Iconoir: MIT; 1,671 consistent SVG icons.

The complete examples are reference-only: never transfer their claims, people, logos, statistics, URLs, or imagery into a new deliverable without separate verification and rights checks.

## Local repositories inspected statically

### sai-poster-studio

- Local snapshot: commit `d897a49` at `research/poster-github/sai-poster-studio`.
- Verified mechanisms: bounded display-text fitting in `src/poster/textfit.js`; font preloading plus PNG/SVG render paths in `src/poster/exportPoster.js`; preview/canvas/SVG decorative parity in `src/poster/decor.js`; canvas-edge alignment actions in `src/poster/Inspector.jsx`; brief-driven examples under `briefs/`.
- Verified limitation: no repository-level license file and no package license declaration was found in this snapshot. Its README credits some upstream MIT projects, which is not the same as licensing the repository as a whole.
- Asset decision: its brief files and rendered screenshots were reviewed as evidence, but none are vendored in the distributable Skill because the repository snapshot does not grant redistribution rights.
- Inference used by this skill: brief-driven documents, bounded text fitting, and preview/export parity are good reusable concepts. No source code from this repository should be redistributed unless its licensing is clarified.

### yft-design

- Local snapshot: commit `9af4cb6` at `research/poster-github/yft-design`.
- License found: MIT, copyright Nevermore.
- Verified mechanisms: Fabric canvas image export and DPI metadata in `src/hooks/useCanvasExport.ts`; local SVG export in the same file; multi-template PDF/PSD conversion requests through the project API; local-font detection in `src/utils/fonts.ts`; alignment-guide tolerances in `src/configs/alignLine.ts`; multi-page thumbnail state in the store.
- Verified limitation: PDF and PSD conversion depend on a backend API, so cloning the client does not establish a self-contained export pipeline.
- Asset decision: this snapshot does not contain the advertised poster-template catalog; its template list and template data are fetched from `/api/design/template/...`. Most of its local asset weight is a set of Chinese font files without per-font license or provenance documents in the snapshot. Those fonts, app screenshots, and editor code are therefore not vendored as a template library merely because the repository code carries an MIT license.
- Inference used by this skill: its editor interaction patterns can inform tooling, but the complete editor is unnecessary for a lightweight, distributable design skill.

## Online sources used as references

### Michaelliv/poster

- Source: <https://github.com/Michaelliv/poster>
- Verified in the repository README: MIT license; single-file React poster authoring; Tailwind-based composition; PNG through its default engine; PNG/PDF/SVG/JPG/WebP through its Chrome engine; multiple authored style examples.
- Inference used by this skill: an HTML/React compositor is the strongest practical route for accurate, editable, repeatable promotional posters. This skill does not depend on or bundle the package.

### PosterCraft

- Source: <https://github.com/Ephemeral182/PosterCraft>
- Verified in the repository README: a FLUX.1-dev-based poster-generation framework targeting text rendering, abstract-art integration, layout, and style harmony.
- License boundary: the repository license is the FLUX.1-dev Non-Commercial License. Do not bundle its model or represent this skill as providing commercial rights to it.
- Inference used by this skill: its separation of aesthetics, text concerns, and refinement supports using generative models for art direction or no-text artwork—not for unchecked final copy.

### OpenDesign

- Source: <https://github.com/EthanGuo2022/OpenDesign>
- Verified in the repository README and license: conversational generation of editable HTML posters with secondary PNG/SVG/PSD outputs; a critic/refinement concept; MIT-licensed code; bundled Noto fonts identified as SIL OFL 1.1.
- Inference used by this skill: a critic loop and editable text layers are valuable workflow patterns. API-dependent claims should be retested before adopting the project itself.

### PosterVerse

- Source: <https://github.com/wuhaer/PosterVerse>
- Verified in the repository README: blueprint creation, graphical background generation, and unified HTML-based layout/text rendering for text-dense posters.
- License boundary: code and dataset are stated as CC BY-NC-ND 4.0 for non-commercial research, with commercial use requiring contact. Do not bundle or adapt its code, dataset, model, or samples into a distributable commercial skill.
- Inference used by this skill: separating blueprint, background, and text rendering is a useful architecture principle independent of its implementation.

### designskills poster-design

- Source: <https://github.com/ArnavPuri/designskills/blob/main/skills/poster-design/SKILL.md>
- Verified license: MIT.
- Inference used by this skill: explicit art-direction, composition, typography, and implementation guidance improves agent decisions. This skill’s wording and structure are independently authored rather than copied wholesale.

### micro-gfx

- Source: <https://github.com/satasuk03/micro-gfx>
- Verified license: MIT; repository presents deterministic seeded SVG generation with a poster mode.
- Inference used by this skill: seeded procedural motifs can help a narrow technical or experimental direction, but they are not a general definition of premium design.

## Distribution rules

- Distribute this skill folder with `assets/reference-library/SOURCES.md` and every included upstream license/notice intact.
- Keep source links and the verified/inferred distinction in this reference.
- Recheck upstream licenses before incorporating any code, font, model, template, screenshot, or dataset.
- Preserve required copyright and license notices if third-party MIT/OFL material is later copied.
- Do not include non-commercial or no-derivatives material in a commercial distribution without separate permission.
- Select a license for this skill itself before public release; no license choice is implied by the licenses of reference projects.
- Treat legal conclusions as a distribution risk review, not legal advice.
