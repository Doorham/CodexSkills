# Presentation deck core

Use for PowerPoint, slide decks, keynote-style presentations, and HTML slide systems.

## Source status

The need for a deck contract, page plan, slide contracts, asset planning, dual deliverables, and editability priorities comes from the internal method documents (`internal-md`). Specific filenames and JSON properties are `pdu-extension`.

## Compiler model

For a new deck or substantial redesign, plan the full sequence below. For a local correction, use the existing source and affected records. Update only changed requirements and dependencies. Do not reconstruct an entire contract set for one edit. A request for review authorizes inspection only.

Plan a full deck in this order:

1. inputs, evidence, brand material, and constraints;
2. deck contract;
3. narrative and chapter sequence;
4. slide contracts;
5. asset plan;
6. route selection;
7. source and deliverables;
8. structural checks, true rendering, contact sheet, and human visual review.

## Deck contract

Use `schemas/deck-contract.schema.json`. Define audience, use context, desired action, delivery method, chapters, target page count, density, visual direction, template boundary, evidence rules, editability expectations, rendering route, delivery chain, output set, and QA.

Use `chapters[].slides` as unique positive integers; all chapters together must cover `1..target_slide_count` exactly. Keep audience as `primary` plus `viewing_context`, outputs as named objects with paths and roles, and QA as `mechanical` / `factual` / `visual` buckets. See examples/deck-contract.example.json.

## Slide contracts

Use one object per page with `schemas/slide-contract.schema.json`. Each page needs a reader question, page job, audience-facing key message, locked information, content blocks, visual regions, assets, density limit, route, editability priority, and validation plan.

Each visual region has a `name` and `purpose`; each validation plan uses the same `mechanical` / `factual` / `visual` buckets. See examples/slide-contracts.example.json.

Keep production notes out of visible slide copy. A slide title should state a useful point, not expose the contract or the author's process.

## Asset plan

Register facts, charts, tables, images, icons, diagrams, generated artwork, logos, and evidence screenshots before production. Use `schemas/asset-plan.schema.json`. Each asset records its purpose, source status, rights status, route, target slides, and QA.

No asset generator may bypass a slide contract and change the message independently.

Use examples/asset-plan.example.json as the minimum concrete shape. Validate the design, deck, slide, and asset documents together so page counts, deck identifiers, and target slides can be cross-checked:

```powershell
python scripts/validate_contract.py design-contract.json deck-contract.json slide-contracts.json asset-plan.json
python scripts/validate_contract_schema.py design-contract.json deck-contract.json slide-contracts.json asset-plan.json
```
