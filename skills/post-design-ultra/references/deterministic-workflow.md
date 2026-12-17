# Deterministic fixed-canvas HTML/SVG workflow

Use this reference when implementing, exporting, and checking a fixed-canvas poster or visual page whose typography and geometry must remain accurate and editable. Do not apply fixed canvas, absolute positioning, or disabled reflow to a real responsive interface.

## Working files

Create a dedicated project folder in the authorized workspace. Keep at least:

```text
poster-project/
|-- source-art.png       untouched working copy when supplied
|-- poster.html          editable composition, or poster.svg
|-- poster.png           exact-size delivery render
`-- qa/                  contact sheets and diagnostic renders when needed
```

Browser profiles, DOM dumps, and temporary captures belong in a verified temporary directory or the project folder, never beside source assets in an unrelated archive.

## Fixed canvas and controlled rendering

Set an explicit canvas and disable incidental browser layout:

```css
html, body {
  margin: 0;
  width: 2160px;
  height: 3840px;
  overflow: hidden;
}
.poster {
  position: relative;
  width: 2160px;
  height: 3840px;
  overflow: hidden;
}
```

Replace the dimensions with the brief. Do not rely on responsive reflow for the final artifact. Preserve source-art aspect ratio and decide crop behavior explicitly.

## Real text and content-sized frames

- Keep formal copy as DOM or SVG text.
- Use local or deliberately bundled font stacks with required glyph coverage.
- Wait for fonts before measuring or exporting.
- Use `white-space: nowrap` only when the design truly requires one line.
- Use `inline-flex`, `width: max-content`, `max-width`, and padding for text frames.
- Reserve space structurally; do not let an absolute badge silently cover text.
- Preserve punctuation, emphasis boundaries, and line-break intent from the brief.

Distinguish **box overflow** from **canvas escape**. Normal font ink can exceed a CSS line box fractionally without visible clipping, so use horizontal overflow checks for fixed one-line text and visual inspection for vertical ink.

## Text fitting

Prefer this order when text does not fit:

1. improve the line break;
2. widen or relocate the text region within the grid;
3. reduce tracking or internal padding within safe limits;
4. reduce secondary copy size;
5. use bounded shrink-to-fit only for a declared role.

Do not allow unbounded automatic shrinking. Record a minimum size per role and fail preflight if the minimum is exceeded.

## Vector geometry

Build rules, frames, arrows, icons, and procedural accents in inline SVG. Share tokens for stroke width, line caps, joins, corner radius, approved hues, and optical size. Compare visible-path centers rather than trusting SVG viewport centers.

## Preflight checks

Check at least:

1. canvas width and height;
2. source-art dimensions or crop when preservation matters;
3. text overflow and minimum fitted font sizes;
4. elements outside the canvas or safe area;
5. required shared edges and baselines;
6. bracketed-element top and bottom deltas;
7. identical typography across equal CTA actions;
8. arrow and icon optical-center offsets;
9. font readiness and missing glyphs;
10. collisions between sequential sections;
11. expected page count and filenames for a series.

Emit a machine-readable result when practical:

```text
PREFLIGHT:{"status":"PASS","overflowCount":0,"outsideCount":0,"missingGlyphCount":0}
```

Do not make pass conditions depend on unstated design assumptions.

## Export

Use a deterministic renderer that can capture the exact viewport. The implementation may vary, but these invariants do not:

- viewport equals requested output dimensions;
- device scale is known and controlled;
- browser chrome and scrollbars do not enter the image;
- local assets are available to the renderer;
- font loading has completed;
- raster dimensions are verified after export;
- vector/PDF output is opened or rendered for verification when requested.

Do not assume PNG, SVG, and PDF are visually identical merely because one source produced them. Font embedding, filters, blend modes, masks, and browser-only CSS need format-specific checks.

## Visual QA

Inspect at least:

- **thumbnail:** information gradient, family consistency, and image focus;
- **full size:** glyphs, punctuation, line breaks, frames, alignment, arrow geometry, local collisions, and texture quality;
- **delivery format:** dimensions, transparency/background behavior, and vector or PDF rendering.

Mechanical checks and visual inspection are both required. Report what was actually verified.
