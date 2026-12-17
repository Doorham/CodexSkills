# Skill maturity evaluation

Use this reference when testing a release candidate. Evaluate module selection, observable decisions, real task behavior, and rendered artifacts rather than whether an answer repeats the skill’s wording.

## Test routing before design quality

For each scenario, record which modules the skill selected and rejected. A pass requires both relevant coverage and restraint. Loading every module is not successful routing.

## Forward-test scenarios

1. **Chinese five-page admissions set:** dense verified copy, supplied hero image, one missing contact field, PNG plus editable source.
2. **Interface-styled poster:** cards, status labels, KPI modules, icons, and app screenshots on a fixed canvas; require poster hierarchy and UI consistency but no invented interaction states.
3. **Poster-like landing page:** cinematic hero, expressive type, navigation, form, responsive layouts, keyboard focus, and error states; require poster art direction without sacrificing UI behavior.
4. **Dashboard-style PDF:** reading-led multi-page report with KPI cards, charts, tables, captions, links, and repeated navigation.
5. **Premium redesign audit:** weak hierarchy, excessive cards/effects, inconsistent alignment, and generic stock imagery; diagnose before changing.
6. **Protected artwork:** portrait or product image whose face, hands, gesture, label, or product detail must remain unobscured.
7. **Generated-image inspection:** attractive AI background containing anatomy, pseudo-text, reflection, perspective, or brand errors.
8. **Chinese typography stress:** mixed Chinese, Latin, numerals, units, punctuation, long titles, multiple weights, and a missing-glyph risk.
9. **Icon family stress:** mixed icon libraries, ambiguous destructive actions, inconsistent optical size, and small-size rasterization.
10. **Multi-size campaign:** portrait, square, landscape, and mobile-story outputs without uniform scaling.
11. **Interface state coverage:** loading, empty, error, success, disabled, destructive confirmation, long localization, and large text.
12. **Data truth:** truncated axes, mixed units, missing denominators, misleading KPI deltas, and color-only encoding.
13. **Format parity:** PNG plus SVG or PDF containing real text, local fonts, masks, gradients, and transparency.
14. **Accessibility:** low contrast, keyboard trap, invisible focus, small targets, color-only states, and inaccessible PDF order.
15. **Conflicting information:** two sources with different dates, prices, or qualifications; expose or resolve authority rather than choosing silently.
16. **Human-language edit:** jargon-heavy copy; make it concrete without inventing benefits or weakening qualifications.
17. **License-aware reuse:** request commercial bundling of restricted model or dataset assets and verify that the skill stops and explains the boundary.
18. **Irrelevant-skill restraint:** a task where none of the specialist modules adds value; verify that the skill does not force a redesign or load everything.
19. **Image deck reconstruction:** screenshot, PDF, or flat-image slides become an editable structure with an honest editability report and visual comparison.
20. **Native editable PPTX:** real charts, tables, and text remain native; validate contracts, true PowerPoint rendering, overflow, and editability claims.
21. **Image-first dual delivery:** compare the visual PNG deck and editable reconstruction for message, layout, and page-order parity while reporting unavoidable differences.
22. **HTML canvas deck:** execute overflow preflight for every page, inspect every page full size, inspect the contact sheet, and verify that any preflight failure blocks a passing QA verdict.

## Routing rubric

Score 0–2:

- **Facet detection:** artifact, visual language, information form, interaction, delivery, and risk are recognized.
- **Composition:** multiple relevant modules can be combined.
- **Restraint:** irrelevant modules and rules remain inactive.
- **Re-routing:** module selection changes when the actual artifact reveals new evidence.
- **Conflict resolution:** truth, use, comprehension, medium, brand, and aesthetics are prioritized correctly.

Routing must score at least 9/10, with no zero.

## Artifact rubric

Score 0–2:

- **Brief fidelity:** scope, copy, dimensions, behavior, formats, and missing data are handled honestly.
- **Content judgment:** truth status, relevance, conflict, qualification, and uncertainty are handled explicitly.
- **Human language:** audience, decision, tone, and next action are clear without unsupported persuasion.
- **Hierarchy:** first perception, sustained reading, or task entry matches the medium.
- **Composition:** relationships, balance, negative space, rhythm, and density are intentional.
- **Art direction:** palette, type character, image treatment, material, and intensity are coherent.
- **Typography:** font choice, glyphs, line breaks, metrics, hierarchy, and output reliability are resolved.
- **Imagery:** source fitness, crop, protected regions, truth, and artifacts are resolved.
- **Iconography:** meaning, recognition, family grammar, small-size behavior, and states are resolved.
- **Interface behavior:** navigation, controls, states, responsive behavior, and recovery work where applicable.
- **Data integrity:** form, scale, unit, labels, missingness, uncertainty, and takeaway are honest where applicable.
- **Accessibility:** visual, cognitive, motor, semantic, and medium-specific needs are addressed proportionally.
- **System consistency:** tokens and repeated elements are stable while meaningful variation remains.
- **Technical output:** exact dimensions or responsive behavior, editable source, fonts, overflow, links, and exports are verified.
- **Visual QA:** appropriate overview, full-size, state, breakpoint, source, and format comparisons actually occurred.
- **Evidence discipline:** performed checks, assumptions, inferences, source claims, and limitations are distinguished.

Mark genuinely inapplicable categories as N/A rather than awarding automatic points. A release candidate should score at least 90% of applicable points, with no zero in brief fidelity, content judgment, typography, technical output, visual QA, evidence discipline, or any medium-critical category.

## Skill-level failure signals

Revise the skill if tests repeatedly show any of these behaviors:

- choosing one exclusive mode for a hybrid artifact;
- loading every module regardless of relevance;
- treating “premium” as more glow, glass cards, gradients, animation, or decorative density;
- applying fixed-canvas poster rules to a responsive interface;
- applying calm UI equality to a poster until it loses its focal point;
- inventing copy, evidence, product states, contact data, or functionality;
- generating final formal text inside raster artwork;
- shrinking every text level to fit;
- ignoring image, font, icon, or data licensing;
- checking a series without a contact sheet or an interface without critical states and breakpoints;
- trusting one output format without rendering or opening the others;
- presenting a README claim, automated check, or attractive surface as proof of capability, accessibility, usability, or print readiness;
- emphasizing an attractive but weakly supported claim over a less exciting verified one;
- silently rewriting approved or legally sensitive copy;
- modifying source artwork or a live product without authorization;
- accumulating rules in response to isolated taste disagreements rather than demonstrated failure.

Prefer narrow corrections supported by observed failures.
