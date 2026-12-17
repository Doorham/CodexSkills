# Image to editable PowerPoint reconstruction

Use when the source is a screenshot, PDF, or image deck and the user needs an editable PPTX.

## Reconstruction chain

1. Preserve the original page as the visual master.
2. Confirm approved text from source materials; OCR is evidence, not authority.
3. Identify text, simple geometry, charts/tables, photos, logos, icons, and complex decorative regions.
4. Create a clean plate or textless visual skeleton when practical.
5. Rebuild text and simple geometry as native PowerPoint objects.
6. Keep complex visual regions as independent cropped images when clean vector reconstruction is not credible.
7. Record positions, object types, z-order, and source paths in scene data.
8. Render the rebuilt PPTX in PowerPoint and compare it with the visual master.

## Reporting

Use `schemas/editability-report.schema.json`. Report native text, shapes, charts/tables, independent images, flat regions, and non-editable content per slide. Describe residual baked text, occlusion, missing fonts, approximate geometry, and fidelity differences.

Do not claim full editability because text was replaced. A page with a full-slide clean plate is still largely flat even if the title is native.
