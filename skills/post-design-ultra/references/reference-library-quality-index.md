# Reference library quality index

Use the compact machine index at `assets/reference-library/QUALITY_INDEX.json` before searching the 646.79 MiB library.

The index root is relative (`.`) so the folder remains portable. After intentionally adding, removing, or replacing reference assets, regenerate counts from the installed Skill root:

```powershell
python scripts/index_reference_library.py assets/reference-library --out assets/reference-library/QUALITY_INDEX.json
```

## Quality classes

- `public-reference`: an externally licensed example, template, preview, or asset. It can guide structure after rights checks but is not proof that it succeeded in a real internal project.
- `production-validated`: an internal sample with a recorded project scope, owner approval, outcome, and allowed reuse. No existing public sample receives this label automatically.
- `unclassified`: do not use until provenance and purpose are reviewed.

The current vendored `ppt-master`, `presenton`, `shadcn-ui`, and `iconoir` groups are all `public-reference`. The experiment contains no production-validated user project sample.

## Retrieval sequence

1. Match artifact, aspect ratio, content structure, audience, density, and delivery route.
2. Query compact index fields before opening files.
3. Inspect two or three previews or design specifications.
4. Choose one primary structural family and at most one secondary surface reference.
5. Open only the selected SVG, JSON, template, or example source.
6. Replace subject matter, names, data, logos, people, URLs, and imagery.
7. Record the chosen references in the design contract or asset plan.
8. Render and QA the adapted result; reference similarity is not acceptance evidence.

## Recommended searches

```powershell
rg --files assets/reference-library/ppt-master/templates/layouts | rg "cover|comparison|timeline|chart|table"
rg --files assets/reference-library/ppt-master/examples | rg "design_spec|svg_final|\.pptx$"
rg --files assets/reference-library/presenton/templates | rg "thumbnail|template.json"
rg --files assets/reference-library/shadcn-ui | rg "dashboard|login|chart|sidebar"
rg --files assets/reference-library/iconoir/icons | rg "search-term"
```

Search by semantic function, not fashion words alone.
