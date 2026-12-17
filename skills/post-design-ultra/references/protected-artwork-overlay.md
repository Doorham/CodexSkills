# Protected-artwork overlay

This is the consolidated `base-svg-overlay` route inside Post Design Ultra. Use it when supplied artwork must remain intact while formal copy, arrows, icons, frames and placement need deterministic construction. These route-specific constraints do not prohibit generated lettering in another user-selected image-first workflow.

Read [design-system.md](design-system.md) for poster hierarchy and optical alignment, and [deterministic-workflow.md](deterministic-workflow.md) for implementation, export and QA. They remain the shared sources; do not maintain a second general design system here.

## Preserve the supplied artwork

- Retain an untouched source. Copy required inputs into the authorized workspace; do not turn source, delivery or archive directories into scratch space.
- Keep the artwork as an image layer with its aspect ratio preserved and crop behavior explicit. Protect faces, eyes, hands, gestures, products, silhouettes and meaningful light paths.
- Generative editing of protected artwork requires the user's actual authorization. Do not redraw a supplied character or retouch the source merely to fit the layout.

## Compose exact formal content

- Use HTML/CSS/SVG for real text, icons, arrows, frames and exact geometry. Do not ask an image model to typeset the formal copy or reconstruct the supplied image on this route.
- Optional no-text backgrounds, textures or isolated decoration may be generated when authorized, then composited deterministically.
- Preserve complete approved wording, punctuation, emphasis, requested dimensions and protected regions. Do not invent missing contact information or destinations.
- Do not default to Pillow for this poster-composition route unless requested. Do not make PSD the default interchange; use a Photoshop-native handoff when the user needs it.
- Size frames from rendered text. Use visible path centers for arrows/icons and declared edges/baselines for alignment. Record expected border-width deltas rather than treating them as failures.
- For a square explicitly required to fit between two reference edges, derive its height from that interval and use the same width when space permits. Do not impose this shape on unrelated elements.

## Check and deliver

Use the shared deterministic preflight: exact canvas/export dimensions, source-art dimensions or crop, text overflow, canvas escape, required shared edges and bracket deltas, equal-CTA typography, arrow optical centers, fonts/glyphs, and collisions. Source-art preservation must be checked in the actual render as well.

Inspect both thumbnail hierarchy/artwork focus and full-size glyphs, punctuation, geometry and protected regions. Code checks alone do not establish visual quality or that artwork was unharmed.

Deliver the requested exact-size PNG and retain its editable HTML/SVG source. Use another output only when requested; report the checks actually performed. Existing PDU routes for editable presentations, responsive interfaces, image-first artwork and other media remain available under their own constraints.
