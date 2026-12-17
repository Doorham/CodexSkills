# Presentation QA

Use for full presentation acceptance on every deck route. For a limited check or local correction, inspect the affected result and its dependencies, and state that scope. Do not issue a full-deck verdict from a partial check. Retain all required checks for a full export or acceptance report.

## Required evidence

- validated design/deck/slide contracts;
- expected page count and order;
- source and asset provenance;
- PPTX package or HTML structure checks;
- full-size render of every page;
- contact sheet;
- content and number verification;
- editability report where PPTX is delivered;
- failure and fallback log.

Every passing or conditional presentation QA report must contain these exact checks with `status: pass`:

- `mechanical-overflow-preflight` — measurable canvas, viewport, shape, and text overflow checks for every page;
- `full-size-every-page` — human inspection of every rendered page at delivery size;
- `contact-sheet` — human series-level inspection.

These checks are complementary. A contact sheet cannot prove that small text is intact, and a mechanical preflight cannot judge hierarchy or comprehension. If a mandatory check fails or is skipped, the report verdict cannot be `pass` or `conditional-pass`.

## PowerPoint checks

- OOXML package opens and slide relationships resolve.
- Native text is present where required.
- Tables, charts, shapes, connectors, and images match the contract.
- No unintended full-slide screenshot hides required editable objects.
- No overflow, clipping, unintended overlap, broken connector, missing glyph, wrong footer, or inconsistent page marker remains.
- PowerPoint COM render is preferred on Windows when safe.

## HTML checks

- Every slide fits the viewport.
- Navigation, keyboard focus, and reduced-motion behavior work when present.
- No clipped text or off-canvas content appears.
- PDF/PNG exports match browser output.
- Execute the page's PDU preflight marker for every slide before rendering. A preflight failure blocks export and blocks a passing QA verdict.

## Report

Use `schemas/presentation-qa-report.schema.json`. Mark checks `pass`, `fail`, `skipped`, or `not-applicable`, and include evidence paths. A skipped check is never silently counted as a pass.

See examples/presentation-qa-report.example.json. Run both contract validators before accepting the report.
