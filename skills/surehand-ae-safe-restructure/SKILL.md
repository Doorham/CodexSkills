---
name: surehand-ae-safe-restructure
description: 对 AE 工程做保持画面不变的结构调整，如拆并预合成、烘焙表达式或重排效果，用像素对比核实。
license: MIT
metadata:
  version: "1.0.0"
---

# Restructure without changing the picture


Structural edits must leave every rendered pixel as it was. The Surehand MCP server (surehand-ae) proves it with
ae_prove_identical. Follow the surehand-ae skill for every edit.

Applies to: un-precomposing, merging or splitting precomps, baking expressions to keyframes, reordering effects,
simplifying rigs (parenting, nulls, expression controls), and renames that expressions depend on.

Start with ae_status and confirm the intended project and comps. Stop on refusal or pause. For inspection or a plan, use read-only queries and the requested dry run. Reserve snapshots, checkpoints and changes for authorized work. Before editing, protect unsaved changes.

## Inherited project: understand it first

1. ae_project_xray: what the render queue pulls in, precomp trees, what every expression reads, links that break
   on rename or reorder, missing items, what makes it heavy. On big projects, narrow it with comps and sections.
2. ae_get_comp_map on the comps you will touch.
3. ae_project_history {action: "snapshot", label: "before"}: records the starting state.
4. ae_checkpoint {action: "save", label: "..."} before the first edit.

ae_project_xray, ae_project_history and ae_precomp_surgery are on demand in a core-tools chat: run them with ae_call.

## Un-precompose and deep duplicate: ae_precomp_surgery

Don't script these by hand: ae_precomp_surgery rewrites every expression reference exactly, refuses what it can't
reproduce, and proves the picture before it changes anything (details: references/precomp-surgery.md).

1. {action: "unprecompose", comp, layer, dryRun: true} or {action: "deep_duplicate", comp, dryRun: true}: the plan.
   Show the user what moves, what is renamed, every expression rewrite and every problem.
2. Problems: report each reason as given. Never work around one with a script. An `override` only when the user
   accepts that those references stay as they are and the pixel proof decides.
3. Run it without dryRun. DONE means proven IDENTICAL and applied. The way back is the one the result names (the
   checkpoint for an un-precompose, {action: "remove_copies", id} for a deep duplicate), not a count of ae_undo steps. DIFFERS means nothing was applied: report the frames, the difference and the
   likely cause, and let the user decide.

## Prove every structural edit

One call: ae_prove_identical {action: "run", comps: [...], steps: [...]}.

- steps are ae_batch steps ({tool, args}). The batch targets one undo step and defaults to atomic mode. Verify any rollback as described below.
- comps: the comps whose picture must not change (up to 4). For un-precompose, prove the parent comp.
- frames (default 5 over the work area) or times: cover what moves, including keyframed sections,
  expression-driven moments, and the first and last frames.
- When the task requires exact equality on every frame, cover the entire affected range at tolerance 0. Report gaps if only samples were checked.
- tolerance: the default 0.5/255 allows only high-bit-depth rounding; 0 requires bit-identical. Never raise it to
  make a difference go away.

When the edit takes several calls or needs a look in between: {action: "capture"}, the edits, then
{action: "compare", id}.

## Read the verdict

- **IDENTICAL** or **IDENTICAL WITHIN TOLERANCE:** report it with the comps and frames checked. Say that only the
  sampled frames were compared (not audio, not the times between samples).
- Before any ae_undo, confirm that the intended change is still the latest undoable action. Follow the tool’s recovery instructions if a preview or other edit intervened.
- **DIFFERS:** never call it identical.
  - Look at what differs: frames, area, largest difference.
  - Then either ae_undo the edit, or explain exactly what changed and why, and let the user decide.
- **Write error, timeout or interruption:** establish whether execution finished. Check any rollback receipt and read back the affected objects against the original state before a retry, repair or undo. Preserve manual edits. If uncertain, stop and report what remains unverified.
- **Comparison failed after a confirmed write:** verify the affected objects and repeat only the comparison with the proof id. If recovery is needed, use the recovery method confirmed for that operation.

## Show what changed

- ae_project_history {action: "diff", from: "before"}: the comps, layers, values, keyframes, expressions and
  effects that changed. Together with the proof: the structure changed, the picture didn't.
- Between two versions: take a snapshot of each (ae_checkpoint save stores one too), then diff with from and to
  set to their labels.

## Faster renders

To find what makes a comp slow and speed it up without changing the picture: ae_render_profile measure, then optimize
with the findings to apply (details: references/render-profile.md).

## Checklist

- [ ] X-ray and comp map read
- [ ] Checkpoint saved, history snapshot taken
- [ ] Every structural edit proved, verdict quoted as given (un-precompose / deep duplicate with ae_precomp_surgery)
- [ ] Every DIFFERS undone or explained
- [ ] History diff shown to the user
