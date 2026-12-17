# Data and information design judgment

Use this reference for charts, dashboards, KPI cards, tables, comparisons, timelines, diagrams, maps, and infographic structures in posters, PDFs, or interfaces.

## Start with the question

Identify what the reader needs to compare, locate, rank, understand, or decide. Do not choose a chart because it looks sophisticated. State the intended takeaway internally and verify that the visual makes it discoverable without distorting the data.

## Preserve data truth

- Confirm source, date, unit, denominator, population, aggregation, and missing-data treatment.
- Preserve uncertainty and important qualifications.
- Do not truncate axes, manipulate area or volume, or use perspective in ways that exaggerate differences.
- Distinguish zero, missing, unavailable, not applicable, and below reporting threshold.
- Keep time intervals and category definitions consistent.
- Label modeled, estimated, projected, or synthetic values.

## Choose an appropriate form

- **Position on a common scale:** precise comparison, ranking, or change.
- **Line:** ordered change, usually time, when continuity is meaningful.
- **Bar:** category comparison or discrete time.
- **Dot or lollipop:** lighter comparison when bars add too much ink.
- **Scatter:** relationship and distribution between two measures.
- **Histogram or density:** distribution, not category comparison.
- **Stacked bar/area:** composition when part-to-whole and total both matter; avoid too many segments.
- **Table:** exact lookup, mixed measures, or values readers must reuse.
- **Map:** spatial question; geography alone is not a reason.
- **Diagram or flow:** process, system, dependency, or sequence rather than quantity.

Pie, donut, gauge, radar, 3D, and decorative pictogram charts require a specific justification. Prefer forms with easier comparison.

## Build hierarchy in dashboards and infographics

- Give each view a primary question and a small number of supporting measures.
- Place key metrics in context with comparison, period, unit, and direction.
- Group filters and controls by scope; show what they affect.
- Use consistent number formats, decimal precision, abbreviations, and sign conventions.
- Keep legends close or label marks directly when practical.
- Use color for meaning and emphasis, not to assign every series a saturated hue.
- Separate annotation, explanation, and action from raw data marks.

## Tables

- Align text by reading structure and numbers by comparable digits or decimals.
- Put units in headers when shared.
- Use whitespace and subtle rules before heavy cell boxes.
- Freeze or repeat headers when the medium supports it.
- Keep row labels visible and avoid horizontal scrolling for essential comparisons when a different structure would work.
- Highlight a row or value only when the emphasis has a declared reason.
- Provide sorting, filtering, and pagination semantics in real interfaces; do not depict them misleadingly in static artifacts.

## Annotation and narrative

Use titles that express the question or evidence-backed takeaway rather than “Chart 1.” Annotate important events, thresholds, outliers, and definitions close to the relevant mark. Avoid turning every observation into a callout.

For a sequence, disclose context before conclusion, then evidence and limitations. Do not cherry-pick a visual range solely to create drama.

## Accessibility

- Use sufficient contrast and redundant encodings such as position, label, shape, or pattern.
- Do not require color-name identification.
- Provide data tables, summaries, or accessible descriptions when needed.
- Use understandable reading order and meaningful labels.
- Ensure tooltips are not the only way to retrieve essential values.

## Data visual preflight

- values match the source and units;
- chart form matches the analytical question;
- scales, baselines, sorting, and intervals are honest;
- labels, legends, and annotations are complete;
- number formatting is consistent;
- uncertainty and missing data are represented;
- the takeaway remains correct in grayscale and at realistic size;
- static and interactive affordances are not confused.
