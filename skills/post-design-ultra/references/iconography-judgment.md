# Iconography and symbol judgment

Use this reference for functional icons, decorative icon systems, arrows, pictograms, badges, logos used as symbols, and diagram glyphs.

## Start with meaning

- Define the concept, action, object, state, or category the icon must communicate.
- Prefer familiar conventions for consequential actions and navigation.
- Do not use a visually fashionable symbol whose meaning depends on guessing.
- Pair unfamiliar or ambiguous icons with text until repeated use establishes meaning.
- Distinguish an icon from a logo, illustration, emoji, decorative mark, and data symbol; they have different requirements.

## Judge recognition and discrimination

An icon must be recognizable on its own and distinguishable from neighbors. Check silhouette, internal negative space, orientation, and the feature that makes the concept unique. Similar actions must not receive nearly identical glyphs.

Test at realistic size, not only enlarged. Remove details that collapse, fill in, or shimmer after rasterization.

## Build a coherent family

Define shared rules for:

- canvas and keyline grid;
- optical size and occupied area;
- stroke width and whether strokes scale;
- caps, joins, terminals, and corner radius;
- curve tension and diagonal angle;
- filled, outlined, duotone, or mixed construction;
- perspective and dimensionality;
- detail density;
- color and state behavior.

Consistency does not require identical geometry. Correct optical weight so circles, diagonals, filled areas, and open shapes feel equally strong.

## Fit icons to containers and text

- Center the visible path, not only the SVG viewBox.
- Align icon and label by optical center or baseline according to the component.
- Keep icon-to-label spacing stable across peers.
- Give irregular silhouettes intentional internal padding.
- Do not shrink a complex icon merely to match a simpler one; simplify it.
- Ensure arrows point from the correct origin to destination and do not rely on font glyph metrics.

## Functional states

For interfaces, define default, hover, focus, pressed, selected, disabled, loading, warning, error, and success behavior only where the state exists. Do not communicate state by icon shape or color alone when misunderstanding matters.

For static posters or PDFs, do not make decorative interface icons look clickable unless the visual language intentionally depicts a product surface and the context is clear.

## Accessibility and culture

- Give interactive icons accessible names independent of decorative labels.
- Hide purely decorative icons from assistive technology.
- Check cultural, directional, and platform-specific interpretations.
- Mirror directional icons appropriately for right-to-left contexts; do not mirror universal media controls or brand marks blindly.
- Avoid icons whose meaning relies on obsolete objects when the audience may not recognize them.

## Source and license hygiene

- Confirm the icon set license and attribution requirements.
- Do not mix multiple libraries without reconciling their geometry and visual weight.
- Preserve original brand marks; do not redraw them into the house icon style without authorization.
- Keep editable vector sources and optimize paths without changing appearance.

## Icon preflight

- meaning is correct and not misleading;
- neighboring icons are distinguishable;
- family grammar is coherent;
- small-size rendering remains clear;
- optical centering and icon-label alignment are resolved;
- states and accessible names are appropriate;
- vectors, strokes, fills, and masks survive export;
- license and attribution are known.
