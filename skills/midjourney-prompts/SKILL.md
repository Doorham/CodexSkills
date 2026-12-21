---
name: midjourney-prompts
description: 编写、修改和诊断 Midjourney 提示词，选择兼容的模型与参考，维护官方指引。仅索要提示词时不生图。
metadata:
  version: "1.0.1"
---

# Midjourney Prompts

The user's current instructions take precedence over Skill defaults. Preserve the requested model, interface, references, and visual requirements when revising a prompt.

## Match the request

- **Write or revise.** Turn a natural-language brief and any authorized inputs into a copy-ready prompt. Use [prompt-craft.md](references/prompt-craft.md) for visual direction, templates, or troubleshooting as needed.
- **Diagnose or explain.** Answer the question first. For a past job, use its actual prompt, model, settings, attachment roles and result where available. Today's web defaults cannot establish what ran. Separate observed conflicts from possible causes and identify the smallest useful check. Include a rewritten prompt only when correction is requested.
- **Check compatibility.** Consult the relevant model, interface and operation in [current-model.md](references/current-model.md). Refresh the specific official source when freshness or a gap matters. If a requested control conflicts with the chosen model, explain what it cannot do and preserve the intended visual effect where possible. Never silently switch models or platforms.
- **Maintain.** Follow [maintenance.md](references/maintenance.md) for weekly checks, explicit full refreshes and scoped Skill audits. Ordinary writing, diagnosis and individual lookups do not trigger a weekly scan or Skill changes.


## Web settings for a new prompt

Read the current model, aspect ratio and effective resolution (Draft, SD or HD) from the available interface or current user evidence. Check the attachment roles and effective controls for this job. For example, Edit Model reference generation normally takes the first reference's ratio, so a matching account default alone cannot settle the ratio. See [web-workflows.md](references/web-workflows.md) for attachment menus, Alpha defaults, Editor, Draft and Thinking.

Omit duplicate `--v`, `--ar`, `--draft`, `--hd` or `--sd` only when the effective setting already carries the requested value. If a control differs or cannot be read, preserve the requirement with supported syntax or state the necessary UI choice outside the prompt. Use supplied settings and disclose only material uncertainty. An unavailable interface need not block writing. Discord prompts cannot rely on web selections.

## Prompt delivery for writing and revisions

- Deliver one complete, self-contained, copy-ready prompt with all current requirements. Partial fragments are appropriate only when explicitly requested. Default to English, omit `/imagine` unless Discord command syntax is requested, and quote literal image text with double quotation marks.
- Describe the complete final image for new generation. An Edit Model job can also compose a new image from authorized original references; distinguish that from further editing an existing result. Every asset first draft, revision, local adjustment, and retry must use a new generation job for the complete asset: do not continue an old edit job, use an old generated result as an editing base, or inpaint locally. Outside asset production, further editing requires the user's explicit request to continue working on their edited image; a critique or uploaded result alone is not that request.
- Identify each authorized reference by actual upload order and purpose. Use originals as supplied unless the user requests processing. Exclude comparison-only images and any prior result not explicitly selected as a reference. Preserve supplied URLs in their platform-specific positions. Keep upload instructions, local paths and revision history outside the copyable text.
- Put useful, compatible controls after the visual text. Follow feature-specific syntax exceptions. Writing and diagnosis are read-only with respect to Midjourney. They do not authorize changing settings, uploading, generating, rerunning, spending GPU time or publishing.

## User-set prompt length limits

Unless the user explicitly changes these limits: English prompts must be **1000 characters or fewer**; Chinese or mixed Chinese-English prompts must be **500 characters or fewer**.

Measure the exact final string deterministically before delivering, saving, submitting, or passing it onward. Include URLs, parameters, spaces, and punctuation; exclude code-fence delimiters and explanation. Do not split one prompt to evade the limit. Compress redundant expression, not confirmed requirements. If every requirement still cannot fit, explain the concrete conflict and ask which constraint may change; do not present an incomplete or over-limit prompt as compliant.

## Evidence and completion

Use current Midjourney official documentation and Updates for factual rules; GitHub popularity is a discovery signal. Distinguish confirmed facts, reproducible community evidence, inference, and unverified claims. An unresolved claim should limit that claim, not stop independent prompt work.

