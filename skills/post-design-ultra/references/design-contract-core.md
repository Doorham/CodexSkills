# Design contract core

Read this before any design, redesign, or implementation task.

## Source status

- The mandatory contract categories are required by the user's internal method documents (`internal-md`).
- File format, identifiers, status labels, and validator behavior are Post Design Ultra implementation extensions (`pdu-extension`).

## Required contract

For a new design or substantial redesign, write one JSON design contract before authoring. For a local correction, reuse and update the existing contract; when none exists, record only the relevant supplied facts, locked content and affected constraints. Do not restart unrelated planning for a small change. Use `schemas/design-contract.schema.json` and include:

- audience and viewing context;
- the action, decision, or understanding the design should produce;
- locked names, copy, numbers, dates, evidence, logos, and protected regions;
- first, second, and third information levels;
- content and density limits;
- visual regions and their jobs;
- supplied, required, generated, and prohibited assets;
- typography, color roles, and prohibited treatments;
- requested output formats and editable source;
- mechanical, factual, and visual QA.

Use the exact JSON shapes in the schema. The semantic categories above do not authorize replacing arrays with ad hoc objects or flattening the `mechanical` / `factual` / `visual` QA buckets. Start from examples/design-contract.example.json when a concrete shape is useful.

For new or substantially redesigned work, establish the contract before styling; for a local correction, establish the affected constraints first. Unknown material stays `unknown`, receives a visible placeholder when necessary, or becomes a blocker. A confident design may not convert missing information into fact.

## Contract behavior

The contract is a working agreement, not a rigid template. Update it when the actual artifact reveals a new constraint, and record the reason. Preserve locked information verbatim unless editing is authorized.

Validate with:

```powershell
python scripts/validate_contract.py path\to\design-contract.json
```

For release or CI validation, also run the Draft 2020-12 schema validator when the optional `jsonschema` package is available:

```powershell
python scripts/validate_contract_schema.py path\to\design-contract.json
```

The validator checks structural invariants only. A passing contract can still contain weak judgment or false content.
