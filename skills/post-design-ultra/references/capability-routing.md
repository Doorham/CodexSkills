# Composable capability routing

Read this reference first. Select modules by observed features rather than assigning the task one exclusive label.

## Scan six independent facets

1. **Artifact:** poster, campaign, PowerPoint deck, image deck, HTML slides, PDF, report, presentation-like page, web screen, mobile app, dashboard, design system, or hybrid.
2. **Visual language:** editorial, cinematic, interface-like, data-dense, minimal, experimental, commercial, institutional, playful, or luxury.
3. **Information form:** headline, narrative, instructions, comparison, form, table, metrics, chart, navigation, gallery, or transactional data.
4. **Interaction:** none, implied, clickable, editable, responsive, stateful, animated, or assistive-technology dependent.
5. **Delivery:** print, screen, social, browser, native app, PNG, PDF, SVG, HTML, prototype, or production code.
6. **Risk:** ordinary taste, brand-critical, fact-sensitive, accessibility-sensitive, financial, medical, legal, safety, or public-facing at scale.

Record a compact internal capability map. Do not burden the user with it unless it explains an important decision.

## Activation matrix

| Signal in brief or artifact | Add these modules |
|---|---|
| “高级,” “现代,” weak visual identity, reference matching | art direction |
| Copy selection, claims, dates, prices, instructions, CTA | content judgment |
| Photo, illustration, product shot, portrait, texture, AI image | image judgment |
| Any consequential text system; Chinese/Latin mixing | typography judgment |
| Icons, arrows, symbols, badges, navigation glyphs | iconography judgment |
| Fixed promotional canvas or distant viewing | poster design system |
| Multiple coordinated pages or variants | multi-poster systems |
| Sustained reading, page navigation, print booklet | PDF editorial design |
| Components, screens, navigation, controls, product screenshot | interface/app design |
| Charts, KPI cards, tables, comparisons, diagrams | data/information design |
| Public use, small text, color-coded meaning, form or navigation | accessibility/human factors |
| Exact export or editable deliverable | deterministic workflow |
| Any material visual delivery | visual QA |
| Any design, redesign, or implementation task | design contract core |
| Presentation, slide deck, PowerPoint, keynote, or HTML slides | presentation deck core + route selection + presentation QA |
| Formal presales, consulting, customer proposal, or tender | presales consulting decks + native editable route by default |
| Leadership review, stage update, annotation-heavy handoff | leadership review decks + native editable route |
| Screenshot, PDF, or image deck requested as editable | presentation reconstruction |

Typography is not automatically deep-loaded for a trivial image-only crop; iconography is not loaded merely because one decorative mark exists. Use expected decision value, not keyword matching alone.

## Hybrid patterns

### Interface-styled poster

Load visual core, poster, interface, typography, iconography, and data modules as supported. Apply component consistency, density control, card hierarchy, status-label logic, and icon semantics. Exclude keyboard behavior, live validation, loading states, and responsive interaction unless the artifact represents or becomes a real interface.

### Poster-like landing page

Load visual core, interface, art direction, image, typography, accessibility, and poster focal-hierarchy guidance. Preserve semantic HTML, responsiveness, navigation clarity, and task completion even when the hero is theatrical.

### Dashboard-style PDF

Load visual core, PDF, interface, data, typography, and accessibility. Use interface density and data semantics without implying that static controls are interactive.

### Product-launch poster with app screenshots

Load poster, interface, image, typography, and iconography. Preserve screenshot legibility and product truth; do not redraw UI states in ways that misrepresent the product.

## Resolve rule conflicts

Use this priority:

1. truth, safety, accessibility, and explicit user constraints;
2. actual use and interaction requirements;
3. content comprehension and task success;
4. medium-specific production constraints;
5. brand system and cross-artifact consistency;
6. aesthetic preference and novelty.

For presentations, choose a rendering axis and a delivery-chain axis independently. `PowerPoint-native` versus `HTML/CSS/SVG` is not the same choice as `direct-native` versus `image-first visual master -> editable reconstruction`.

Poster drama may amplify a UI hero but must not obscure navigation. UI consistency may organize a poster but must not flatten its focal hierarchy. Print constraints may limit effects that work in a browser.

## Re-route during the task

Initial briefs are incomplete. Re-run the feature scan after opening the actual artifact, after a major redesign, and when QA reveals a new failure class. Add a module when evidence appears; do not keep irrelevant modules active out of habit.

If no module materially helps, say so and do not force the skill onto the task.
