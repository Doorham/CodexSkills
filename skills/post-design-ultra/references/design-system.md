# Poster information and optical gradient system

Use this reference when deciding hierarchy, spacing, alignment, color, effects, and artwork protection.

## Information gradient

A poster for distant viewing is not a document enlarged to portrait size. Establish a deliberately steep reading gradient:

1. **L1 — promise:** the single idea that must survive thumbnail view.
2. **L2 — transformation or proof:** what changes, why it matters, or why to believe it.
3. **L3 — offer structure:** modules, dates, audience, outcomes, or deliverables.
4. **L4 — action:** consultation, booking, purchase, registration, or application path.
5. **L5 — support:** location, duration, contacts, qualifications, disclaimers, and placeholders.

Do not solve dense copy by shrinking everything. Lock L1, L2, offer structure, and action entry first; compress or relocate support information afterward.

## Alignment is a visible relationship

Alignment means shared geometry, not similar-looking positions.

- Give groups explicit left, right, top, bottom, center, or baseline anchors.
- Let text, its frame, and its accent line share the same declared edge system.
- Align differently sized phrases on a deliberate visible baseline unless the brief requires another relationship.
- Size frames from rendered content using `inline-flex`, `width: max-content`, and deliberate padding rather than guessed widths.
- Use cards only when grouping improves comprehension.

### Two-reference bracketing

When an element must occupy the interval between two existing references, treat it as a constraint:

```text
element.top    = upper_reference.top
element.bottom = lower_reference.bottom
element.height = element.bottom - element.top
```

Do not center it by eye. Record and validate the deltas after rendering.

## Artwork and negative space

- Identify protected regions: face, gaze, hands, gesture, product, silhouette, and meaningful light paths.
- Prefer formal text in genuine negative space.
- Use directional dark fields or masks only where needed for readability, and transition them into the image.
- Preserve the artwork’s camera angle and visual tension.
- Do not cover the features that make the image emotionally legible.

## Hue and gradient discipline

- Use no more than two clearly identifiable accent hues. Neutrals may bridge them.
- A controlled two-hue collision is valid when both hues belong to one optical system.
- Do not introduce a third obvious hue merely to differentiate another label.
- A gradient must explain direction, hierarchy, or material.

Choose one global optical logic: one reflection direction, one brushing direction, or one coherent radiation center.

## Text materials and shadows

Material effects are legitimate when they support hierarchy. Useful options include restrained two-hue glass, a detached single-line echo, a thin highlight layer, anisotropic metallic brushing, or subtle bloom on the highest-priority words.

- Do not place a hard black shadow behind white text to rescue a bad location.
- Prefer moving the copy or adding a soft directional field behind the whole group.
- Do not stack bevel, glow, outline, flare, and reflection on every label.
- Keep small and support copy materially simpler than the headline.

## Modules, icons, and action rows

- Let repeated modules share structure without forcing equal copy into undersized boxes.
- Use a common icon grammar: stroke width, cap style, corner radius, and visual scale.
- Draw arrows as SVG paths, not emoji or font glyphs.
- Center icons and arrows by their visible paths, not only their boxes.
- Equal actions need identical font size, weight, effect, and column treatment.
- Contact and QR placeholders must be legible but subordinate to the action row.

## Thumbnail verdict

At thumbnail scale, confirm that L1 is unmistakable, L2 and the offer structure are discoverable, the action path forms one destination, the artwork retains emotional focus, and the accents feel like one system. If the verdict requires zooming in, the information gradient is unfinished.
