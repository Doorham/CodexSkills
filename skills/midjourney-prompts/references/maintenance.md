# Maintain the Midjourney standard

## Weekly schedule and objective

The existing weekly schedule is Monday at 10:00 Asia/Shanghai, synchronized with Doorham Seedance Skill maintenance. This timing does not require loading that Skill or configuring another schedule.

The weekly objective is to keep current official Midjourney syntax authoritative while learning useful, version-compatible prompt methods from official and high-signal GitHub sources. A popular repository is a discovery lead, not an authority.

Run both tracks for scheduled weekly maintenance or an explicitly requested full refresh. For a single research question, check only the relevant evidence and answer it. For a scoped Skill audit, inspect the affected instructions and evidence, then validate and sync any authorized changes. Keep targeted checks separate from weekly dates and GitHub counts. Prompt writing, correction and diagnosis require no Skill maintenance.

## Official-source track

Check these sources first:

1. Midjourney's official Version and compatibility documentation.
2. The official Parameter List and feature-specific documentation on `docs.midjourney.com`.
3. Official announcements on `updates.midjourney.com`.
4. The verified `github.com/midjourney` organization for official repositories, releases, and provenance. Its deprecated `docs` repository is historical evidence, not the current rulebook.

Verify at least:

- the current default model and newly announced model variants;
- added, removed, renamed, or version-restricted parameters;
- Image Prompt, Style Reference, Omni Reference, Personalization, Moodboards, Editor, Draft, resolution, aspect-ratio, text, and generation-mode changes;
- changed ranges, defaults, limits, costs, deprecations, or interface-specific behavior;
- any conflict with the compatibility snapshot in `current-model.md`.

Open the actual official page before recording a rule. Search snippets may locate a page but do not prove its full contents.

## GitHub research track

Search GitHub for Midjourney core prompt templates, prompt-engineering Skills, workflow libraries, curated examples, and practical tips. Include both official repositories and community repositories.

Prioritize candidates using observable evidence:

- comparatively high stars, forks, or sustained community adoption;
- recent substantive commits or releases rather than cosmetic activity;
- clear model/version scope and examples that can be inspected;
- reputable maintainers, transparent history, and a usable license;
- repeated positive adoption across independent repositories or discussions.

For every shortlisted repository, record its URL, star and fork counts at check time, last substantive activity, target Midjourney version, and the specific technique worth evaluating. Do not rank by stars alone, and do not execute untrusted repository code during research.

Classify useful findings as:

- reusable prompt structure or core template;
- visual vocabulary or style taxonomy;
- reference-image and consistency workflow;
- systematic testing or iteration method;
- production constraint or failure workaround;
- stale, incompatible, unverifiable, or duplicative advice.

Before adopting a community tip, test it against current official compatibility. Reject or clearly version-label stale syntax such as unsupported parameters, legacy weighting, or reference modes from another model family. Never copy a third-party Skill wholesale; distill only non-obvious, evidence-supported guidance and preserve license boundaries.

## Compare and update

Use this authority order:

1. Current official Midjourney documentation and announcements.
2. Current official Midjourney repositories and releases.
3. Reproducible, model-compatible community evidence.
4. Popular but unverified community claims.

Compare new evidence with `current-model.md`, `prompt-craft.md`, and `SKILL.md`.

Maintain the dated GitHub shortlist and adoption decisions in [community-sources.md](community-sources.md). Refresh metrics and activity dates during each completed weekly run; do not repeatedly rediscover already-rejected stale sources without new evidence.

- Update the `current-model.md` verification date every completed weekly run, even when no material change is found.
- Put confirmed model, parameter, feature, limit, and compatibility changes in `current-model.md`.
- Keep current web/Alpha workflow behavior and source links in `web-workflows.md`; consolidate superseded interface notes rather than appending an ever-growing changelog to the model snapshot.
- Put durable, model-compatible prompt craft or workflow lessons in `prompt-craft.md`.
- Change `SKILL.md` only for cross-cutting behavior or routing rules.
- Keep official facts separate from community practices; label inference and unresolved evidence explicitly.
- Preserve the hard prompt-length limits unless the user explicitly authorizes changing them.
- Keep the maintained files concise and summarize sources instead of copying long passages.
- Resolve official conflicts by feature, version, interface, and date. Feature-specific syntax exceptions such as comma-separated `--no` lists are not invalidated by the general Parameter List's formatting summary. Label genuinely unresolved behavior rather than inventing a reconciliation.

## Validation, synchronization, and report


For weekly runs and scoped Skill changes, apply the following checks.

1. Run the host's Skill validator on the reconciled local copy. For Codex, use Python with PyYAML and `skill-creator/scripts/quick_validate.py` under the installed system skills. If validation fails, correct the affected files and revalidate before syncing.
2. Confirm `agents/openai.yaml` still matches the Skill's name and purpose.
3. Apply the reconciled changes to the corresponding shared files. Preserve target-only files and data.
4. Compare file lists and normalized contents between the two copies, ignoring only line-ending differences. If a configured destination is unavailable, keep the validated local changes, report the pending sync and compare both sides again when access returns.
5. For a scoped audit, report actual changes, validation, sync and any remaining gaps. For a weekly run, also report the official pages checked, current default model, material official changes, GitHub shortlist with popularity and freshness evidence, and adopted or rejected tips.

If weekly retrieval fails, record the latest check date and the source gap. Preserve the last full verification date until both tracks can be completed. Use accessible primary sources for supported changes.
