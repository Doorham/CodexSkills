# Page prompt format

Use this as an internal checklist. The delivered prompt must read as one coherent, directly copyable instruction rather than a form or a list of internal fields.

## Complete prompt contents

1. **Page job** — what the audience should understand or feel after seeing the page.
2. **Exact visible text** — reproduce verbatim the approved titles, subtitles, labels and body copy assigned to this generated image. Keep text assigned to native HTML assembly out of the generated artwork and reserve its agreed space. Do not rewrite either category during visual production. When background and title must be generated together, require both in this one image rather than a separate title asset.
3. **Overall visual** — describe the full page in the agreed aspect ratio, its atmosphere, scene or abstract system, composition, hierarchy, whitespace, and reading path. Carry useful relationships learned from the adopted Overview's renders and HTML into this page's information design: title/content scale, grouping, alignment, spacing and asset/text balance. A request for matching colors and materials alone does not carry layout intent.
4. **Typography** — describe suitable Chinese and Latin type character, weight, scale relationships, spacing, alignment, and any emphasis effect. Do not rely on a font name alone.
5. **Color and light** — define dominant dark/light values, restrained accent colors, glow radius and intensity, contrast, materials, reflections, and depth.
6. **References** — state the limited role of each selected reference in actual upload order, such as title position/letterform structure, surface finish, color/light or composition. A flat positioning reference must not override the artistic reference's material. Include brands, people, copy and data only when assigned to the current content; otherwise exclude them. An asset can be both a reference and required final content: preserve both roles rather than excluding or replacing that original.
7. **Reserved asset slots** — when needed, give the exact count, verified source aspect ratio, location, relative size, crop/fit rule, overlap, stack order, safe margin, and intended interaction. Reserve usable space without generated substitute content or a finished asset frame. Place actual assets before native HTML framing; keep asset-specific borders, avatar rings and fitted backing frames out of the generated baseplate unless the user explicitly assigns them to generation. Check that broad instructions for glass panels/cards do not contradict this exclusion. Positioning guides communicate reserved space, not a request to turn placeholder outlines into finished frames. See [asset framing](overview-html.md#fit-frames-to-actual-assets).
8. **Output controls** — require a clean presentation page in the agreed aspect ratio and resolution, sharp readable text, safe margins, no watermark, no mockup frame, and no unrelated decorative text.
9. **Must avoid** — name page-specific failure modes: misspelled Chinese, invented logos, fake screenshots, excessive gradients, meaningless corner frames, heavy glow, clutter, or any conflict with the approved design contract. Distinguish an unwanted shared foreground surface from required desks or props inside individual scenes; an object-level rejection does not authorize deleting every object of that class. Resolve conflicting spatial requirements in the full prompt before adding more prohibitions.

For a complex multi-person composition, separately adopted single-scene images may serve as reconstruction references when that production sequence is authorized. Describe each scene's identity, activity and relationship to the complete page; retain natural working poses and required local props. Reconstruct a coherent page rather than requiring a mechanical collage or every person to face the camera. This is an optional composition method, not permission for extra generations or reference uploads.

## Keep the brief complete without overconstraining composition

The contents above are an internal completeness check, not nine sections to paste into every prompt. In a model-composed Image First page, state the exact copy, communication priority, agreed visual relationships and reference roles in concise natural language. Let the model arrange the page unless a position or geometry is required by the user or downstream assembly. Do not turn every checklist item into another spatial restriction; shortening removes repetition, not requirements.

Distinguish subject appearance, surface finish, color/light and composition references. Photographs used to identify supplied objects need not retain their original camera angles when the authorized output is a newly composed scene. Reconstruct a plausible shared viewpoint and lighting instead of requiring incompatible source perspectives to remain unchanged. Preserve original geometry when the asset itself must be placed intact; scene reconstruction is a different responsibility, not permission to warp originals. A request for longer focal length does not imply macro scale, and a tighter crop must not invent a misleading quantity of supplied items.

When constraints conflict, identify the intended invariant (for example recognizable products, coherent space or a subordinate supporting visual), release the conflicting implementation constraint, and rewrite the complete fresh-generation brief. Remove contradictory instructions. Use the authorized original references for their assigned roles. Never upload an intermediate result as an editing base. An adopted color relationship can remain positive while material or hierarchy is corrected; do not reject or freeze an entire image because of one attribute.


## Slot manifest

Create a small manifest only when packaging needs machine-readable placement data. This record is not pasted into the image prompt verbatim.

```json
{
  "slot_id": "page201_image_stack",
  "count": 4,
  "aspect_ratio": "16:9",
  "placement": "right half, centered vertically",
  "fit": "contain",
  "stack": "four cards with small diagonal offsets; rear cards remain visibly identifiable",
  "interaction": "click sequence on one slide",
  "pdf_state": "all four cards visibly stacked"
}
```
