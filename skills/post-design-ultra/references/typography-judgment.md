# Typography judgment

Use this reference for font selection, hierarchy, Chinese and Latin composition, line breaking, text fitting, type effects, font loading, and output reliability.

Typography is simultaneously language, image, measurement, and software. Judge all four.

## Assign type by role

Define roles before choosing families:

- display or campaign voice;
- primary heading;
- secondary heading;
- body or explanatory text;
- label, navigation, metadata, and caption;
- data numerals and tabular values;
- action, warning, or status text;
- code or technical notation when needed.

Use as few families and weights as the artifact can support. Create hierarchy with scale, space, position, and contrast before multiplying styles.

## Judge font character

Evaluate whether the family’s construction supports the message:

- humanist versus geometric;
- formal versus informal;
- editorial versus utilitarian;
- quiet versus expressive;
- condensed versus wide;
- historical versus contemporary;
- soft versus mechanical;
- high contrast versus monolinear.

Do not treat these as fixed emotional truths. Inspect the actual language, weight, size, and setting; the same family behaves differently in a headline and a paragraph.

## Pair fonts by function

- Pair for complementary roles, not visible difference alone.
- Look for compatible proportions, x-height or Chinese character body, stroke color, terminals, and numeral behavior.
- Let one family carry most of the system; add another when it solves a real expressive or functional need.
- Avoid pairing two attention-seeking display faces.
- Check punctuation, symbols, currency, arrows, and numerals—not only alphabet samples.

## Chinese typography

- Verify required simplified or traditional glyph coverage in every used weight.
- Inspect character body, counters, stroke density, punctuation position, and Latin companion behavior.
- Use tracking cautiously. Wide tracking may support short labels but usually damages continuous Chinese reading.
- Control line breaks by meaning and silhouette. Avoid stranding punctuation, particles, units, or a weak final character when a better break exists.
- Keep Chinese punctuation conventions consistent; do not mix full-width and half-width forms accidentally.
- Judge mixed Chinese, Latin, numbers, and symbols optically rather than trusting default baselines.
- Avoid synthetic bold or italic transformations that deform Chinese glyphs.

## Hierarchy and reading comfort

- Make adjacent levels clearly different in role, not merely two pixels apart.
- Balance font size, line height, measure, paragraph spacing, and column width as one system.
- Give headings enough following space to attach to their content and enough preceding space to separate sections.
- Use weight and color sparingly inside body text; excessive inline emphasis fragments reading.
- Maintain stable label, value, caption, and footnote treatments across repeated structures.
- Inspect long real copy, not only short placeholders.

## Text fitting and responsive behavior

Prefer semantic reflow and better line breaks before shrinking. Set minimum sizes by role. Bounded shrink-to-fit is appropriate for controlled display text, not a substitute for layout.

For responsive UI:

- allow containers and type to reflow across defined breakpoints;
- test long translations, large accessibility text, and user-generated content;
- avoid fixed-height text containers unless clipping is intentional and communicated;
- preserve control labels and critical actions before decorative copy.

For fixed posters and exports:

- measure after fonts load;
- distinguish text-box overflow from visible ink clipping;
- verify final line breaks and punctuation in the rendered output;
- avoid rasterizing formal text before the last required stage.

## Optical details

- Adjust mixed-size baselines by visible form.
- Correct overshoot for round glyphs, numerals, and punctuation where necessary.
- Use tabular numerals for changing aligned values and proportional numerals for ordinary prose unless the design requires otherwise.
- Align currency, decimals, units, and comparison signs consistently.
- Judge all-caps Latin tracking separately from title case and lowercase.
- Avoid outlines, shadows, gradients, and clipping masks that reduce character clarity at delivery size.

## Technical and licensing checks

- Confirm font license permits the intended embedding, distribution, web serving, editing, or commercial use.
- Prefer actual family files and declared weights over synthetic browser styles.
- Wait for font readiness before measurement and export.
- Verify PDF/SVG embedding or deliberate outlining when required, understanding the editability tradeoff.
- Test fallback behavior and missing glyphs.
- Record exact family names and versions when reproducibility matters.

## Typography preflight

- copy, language, punctuation, and numerals are correct;
- role hierarchy is visible at realistic size;
- line breaks preserve meaning and good silhouettes;
- body text remains comfortable rather than merely fitting;
- no missing glyph, font substitution, or synthetic style appears;
- equal elements use equal typography;
- fonts are licensed and embedded or packaged as intended;
- raster, vector, PDF, and browser outputs preserve the expected metrics.
