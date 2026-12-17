# Native editable PowerPoint

Use when the final PPTX must remain a real working document.

## Before build

- Record each slide's free-text editability priority and rationale.
- Identify objects that must remain native: text, shapes, tables, charts, connectors, and template elements.
- Inspect a supplied template's master, layouts, placeholders, theme, fonts, recurring footer, and slide-size contract before editing.
- Prefer a small proof slide when template inheritance or unfamiliar chart behavior is risky.

## Build rules

- Keep formal copy as native text.
- Use native tables and charts when exact values or later revision matter.
- Use native shapes and connectors for maintainable simple diagrams.
- Keep photos, screenshots, logos, and complex illustrations as independent images.
- Do not duplicate elements already supplied by a master or layout.
- Preserve source data and speaker-note citations when evidence matters.

## After build

Run `scripts/inspect_pptx_editability.py` and report actual object categories. Do not claim that the whole deck is editable when a large visual master or complex chart remains flat.

Use PowerPoint COM true rendering through `scripts/render_powerpoint_com.ps1` only if no user PowerPoint process is open. The script must time out and clean up the automation process.
