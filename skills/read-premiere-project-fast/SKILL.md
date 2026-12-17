---
name: read-premiere-project-fast
description: 不启动 Premiere，读取或对比本地及共享盘已保存的 .prproj 文件，提取序列、执行分镜、镜号、对白与素材引用，判断进度。
metadata:
  version: "1.0.0"
---

# Read Premiere Project Fast

Extract the requested sequence from the exact `.prproj` within a 20-second retrieval budget. Report the extracted facts accurately, then continue any interpretation or creative follow-up already requested by the user. The retrieval budget does not terminate the parent task or truncate its answer.

For any request that requires interpreting execution-storyboard content, read [references/execution-storyboard-reading.md](references/execution-storyboard-reading.md) completely before answering. Skip that reference only for raw project metadata or mechanical diff tasks that do not require storyboard interpretation.

This reader sees saved file contents only. For a live timeline, unsaved edits or a write, use an available live Premiere connection within the requested scope. If the request includes both versions, identify the saved and live results separately. A failed read never authorizes an app launch, save or overwrite.

## 20-second hard circuit breaker

Start one wall-clock retrieval budget when file access and extraction begin. Reasoned reporting and already-authorized follow-up work are outside this retrieval budget.

- At 5 seconds without opening the exact file, abandon that path and try its exact mapped-drive or UNC equivalent once.
- At 12 seconds, stop optional inspection and prepare the extracted or partial result.
- At 17 seconds, stop optional retrieval calls and prepare the extraction result.
- At 20 seconds, stop further retrieval attempts and report the extracted facts plus any precise retrieval blocker; continue the parent task where the available evidence permits.
- Include path fallback and the ASCII-safe retry in the same budget. Never restart the clock by changing methods.
- The script enforces a process watchdog: by default it kills its reader worker after 17 seconds, discards incomplete JSON, writes an ASCII-safe timeout error to stderr, and exits with code 124. Pass `--timeout-seconds` with a smaller remaining retrieval budget when preparation has already used part of the original 20 seconds; do not restart the clock or retry after timeout.

## Fast path

1. Use the exact project path supplied by the user. Do not enumerate its parent, drive root, or share.
2. Prefer the bundled workspace Python; avoid the WindowsApps alias.
3. Run `scripts/read_prproj.py` once against the exact path and user-named sequence. Use `--ascii-safe` on the first run so terminal encoding cannot force a retry.
4. When the user names a target shot group or full shot number, interpret the requested scope from the user's wording and pass the target to the single `--scene` parameter. The script still parses the complete selected Sequence, then emits only the requested region. Do not dump the complete Sequence JSON and filter it afterward.
5. Use `scene_card_assets` to determine shot structure and boundaries; use `text_items` and `caption_items` to read performance, camera, scene, narration, and dialogue. Never search `text_items` for `MainFrame` or `ExtraFrame` assets.
6. If no target scene is requested, read the complete chronology and focus on `tail_items` as appropriate. If a previous JSON result exists, use `--baseline` and report only added, removed, retimed, or rewritten items.
7. Finish the extraction stage promptly. Avoid unrelated inspection in this stage; pass the extracted facts into the user-authorized interpretation or creative task and complete it.

Targeted extraction:

```powershell
& <python> <skill-dir>\scripts\read_prproj.py <exact-project-path> --sequence <sequence-name> --scene <target> --ascii-safe
```

General extraction when no target scene is requested:

```powershell
& <python> <skill-dir>\scripts\read_prproj.py <exact-project-path> --sequence <sequence-name> --tail-seconds 45 --ascii-safe
```

Parse the escaped JSON before answering. Do not expose `\uXXXX` escapes to the user.

Diff:

```powershell
& <python> <skill-dir>\scripts\read_prproj.py <exact-project-path> --sequence <sequence-name> --baseline <previous-result.json>
```

Save a baseline only when useful:

```powershell
& <python> <skill-dir>\scripts\read_prproj.py <exact-project-path> --sequence <sequence-name> --save-baseline <result.json>
```

## Garbled-output rule

- Treat replacement characters, mojibake, or unreadable Chinese as a terminal transport problem.
- Use `--ascii-safe` on the first and only extraction. Decode the result through a JSON parser before answering.
- Do not expose `\uXXXX` escapes to the user.
- Do not rerun the parser merely because direct terminal rendering is garbled. Do not inspect raw XML, probe encodings, modify console code pages, read parser source, or benchmark alternatives.
- If the ASCII-safe extraction fails, report readable structural facts and the exact blocker after stopping retrieval at the original 20-second deadline.

## Path policy

- If a mapped path has not opened by 5 seconds, resolve only that drive with `Get-SmbMapping -LocalPath 'X:'` and retry the same relative path through its UNC target.
- If a UNC path fails and an existing mapped path is known, retry that exact mapped path once.
- Do not recursively enumerate directories, drives, shares, backups, or alternate project versions.
- Do not create a network mapping unless the user explicitly asks.

## Premiere parsing rules

- Detect GZip by magic bytes and decompress in memory; accept plain XML as fallback.
- Parse the selected sequence's video tracks and its caption track group (`CaptionDataClipTrack`, usually TrackGroup Index 2). Decode caption text from `BlockVector → Block → FormattedTextData` (base64 blob with a length-prefixed UTF-8 payload); decoded captions land in `caption_items` and `tail_items`.
- A `FormattedTextData` entry can carry only a `BinaryHash` reference. When its inline payload is empty, resolve the same hash to a nonempty `FormattedTextData` payload elsewhere in the project before decoding; an empty reference must not overwrite shared data.
- Treat the selected Sequence as an AI-video execution storyboard, not as a finished edit. Do not infer content from its possibly temporary name, and do not treat the current timeline end as the story ending.
- Treat text-component `InstanceName` values as visible execution-card text.
- Interpret top text as the shot overview, middle text as detailed performance, and bottom camera or scene text as framing, movement, spatial relationships, and environment.
- Treat white text displayed along the bottom of the frame as narration or character dialogue. In Premiere it lives on the caption track (`CaptionDataClipTrack`), not on the video text tracks. It is part of the execution storyboard's information and must be extracted, kept in chronological order, and included when reporting the corresponding shot.
- Do not treat bottom white narration or dialogue text as a shot number or use it to infer shot boundaries.
- Group consecutive cards with the same shot number into one sub-shot. Read repeated overview text once, but preserve every distinct performance stage, camera change, and narration or dialogue entry in chronology.
- Preserve overlapping and concurrent actions. Do not insert pauses or rewrite simultaneous actions as fully sequential actions unless the storyboard explicitly does so.
- Distinguish performance stages from cuts. Multiple cards, action changes, camera moves, characters, or props inside one shot number do not create new sub-shots.
- Resolve media through `SubClip → Clip → Source → Media → ActualMediaFilePath`.
- Preserve the user's original numbering for character, prop, environment, storyboard, and reference-video assets. Do not renumber them.
- Report track indexes unless the project or user defines their meanings.
- Never infer subjective visual performance or audio emotion from XML alone.

## Execution-storyboard numbering

- Determine shot numbering directly from shot-card asset filenames; do not open or inspect the card images.
- `MainFrame (N)` identifies shot group `NN`. `ExtraFrame (M)` identifies sub-shot `MM`. The complete shot number is `NNMM`.
- When a `MainFrame` region contains no `ExtraFrame`, use sub-shot `00` by default.
- Treat these filename-derived cards as the sole shot-boundary authority. Do not infer boundaries from text, edit points, card count, audio, performance, camera changes, or other assets.
- Interpret whether the user wants a shot group or an individual shot from the request itself. Do not force the task into separate rigid workflows; pass the understood target to `--scene`.

## Diff policy

Compare entries by track, start, end, text, asset name, and asset path. Report duration and text-count changes, new or removed cards, and added, removed, rewritten, or retimed text. Flag placeholders such as `占位符` separately from confirmed structural changes. Do not search for older projects unless the user supplies one or requests version discovery.

## Forbidden slow paths

- Do not launch or control Premiere, play the sequence, or inspect the timeline through screenshots.
- Do not reverse-engineer the XML schema or investigate encoding after the script succeeds.
- Do not repeat benchmarks or validate the same result through multiple methods.
- Do not mix browsing, messaging, audio analysis, creative writing, or external delivery into the read operation.

## Response format

Lead with:

```text
读取耗时：__。目标序列：__。最新准确场序：__。本次修改：__。待设计或疑似问题：__。
```

If the fuse trips, state how far parsing progressed, what was extracted, the exact blocking operation, and that the 20-second circuit breaker stopped further retrieval attempts.

For a full execution-storyboard read, report each requested sub-shot with its complete shot number, overview, opening layout, chronological performance stages, overlaps or concurrent actions, camera and scene instructions, bottom white narration or dialogue, referenced materials, cut continuity, and unresolved facts. Mark uncertainty instead of inventing missing information.
