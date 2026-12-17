---
name: surehand-ae-delivery
description: 在 After Effects 中用 Surehand 做交付质检、压力测试、批量版本、本地化或渲染农场准备。
license: MIT
metadata:
  version: "1.0.0"
---

# Delivery QC against the user's spec


Uses ae_preflight from the Surehand MCP server (surehand-ae). Preflight changes nothing in the project. In a chat
with only the core tools loaded, run it as ae_call {tool: "ae_preflight", args: {...}}. Follow the surehand-ae
skill for every edit.

Start with the requested job. Preflight, versions, stress tests, farm planning and localization are separate workflows. For an AE operation, use ae_status to confirm the project and permission mode. Stop on refusal or pause. A check alone ends with findings. Only apply fixes, queue, render or submit work within the requested scope.

## Rules

- The spec is the user's own. Use the user’s instructions and any supplied delivery document (client, broadcaster, platform).
  Never invent, assume or fill in a "standard" value. A missing number is a question for the user, or a section
  left out.
- Report the verdict word exactly as the tool gives it: PASS, FAIL (n), WARNINGS (n) or INCOMPLETE (...).
- Never call something PASS when a check didn't run. INCOMPLETE is not a pass; say which checks didn't run and why.
- Quote timecodes exactly as the report gives them. Don't convert them to seconds or frames.
- ffmpeg (for the file checks) is downloaded only with the user's explicit consent. Ask first (it is about
  60-80 MB); only after a yes, pass allowFfmpegDownload: true.

## Workflow

1. **Write the spec.**
   - ae_preflight {action: "schema"} returns the shape and the JSON schema.
   - Fill in only the requirements provided. Leave out sections it doesn't cover: a check runs only when
     its section is in the spec.
   - Pass the spec inline, or use an authorized .json path. Reuse the same spec when rechecking.
2. **Check the project:** ae_preflight {spec, target: "project"}. comp overrides spec.comp.
3. **If fixes were requested**, fix what fails.
   - Fix only what the report flags. Don't restyle, retime or "improve" anything else.
   - When a fix is a creative decision (moving a title, shortening text that reads too fast, changing a color),
     ask first.
   - Group related fixes in one ae_batch. Read back the affected targets and report confirmed fixes. Changes may omit edits.
   - On error, timeout or interruption, check execution and [reconcile partial writes](../surehand-ae/SKILL.md#verify-every-edit) before further edits or undo. Pause if uncertain.
4. **After a fix, check again** with the same spec. Repeat until nothing fails, or what remains needs the user's decision.
5. **Check the rendered file.**
   - Use the specified existing render. Only queue or render if requested, with the user’s own settings. If no file is available, report file checks as pending.
   - Then ae_preflight {spec, target: "file", file} or target: "both".
6. **Report:**
   - the verdict word;
   - the remaining findings with their timecodes;
   - every edit made;
   - every check that didn't run, and why.

## Versions from data

When a CSV / JSON file becomes many versions of a comp (names, scores, prices, bars, photos), use
ae_versions_from_data: it builds every row in one undo step and checks every row (values, text overflow and frame,
glyphs, fonts, bar sizes, footage). Follow references/versions-from-data.md for the workflow.

## Stress test

Before a comp goes to editors or a client, ae_stress_test measures what breaks with worst-case inputs (long
German, Arabic, CJK, empty, huge numbers, the user's own rows) on a scratch copy, and which expressions break in
After Effects in another language. Follow references/stress-test.md for the workflow.

## Render farm and chunked renders

When a render goes to a farm or another machine, or a long render should be split across processes or machines, use
ae_farm: a manifest of exactly what the render needs, a check of a node against it, a chunk plan with aerender
commands and scripts built from the render queue item's own settings, local parallel runs, and a verify that proves
every frame is there once and complete. Follow references/render-farm.md for the workflow.

## Localization

For translations (export the texts, import a version per language, fit by the user's rules, Hebrew and Arabic right
to left), use ae_localize. Follow references/localization.md for the workflow.

## Notes

- maxFindings shortens the list; the counts stay complete.
- timeBudgetSeconds bounds the frame-by-frame project checks. When the budget stops a check, the report says so:
  pass that on.
