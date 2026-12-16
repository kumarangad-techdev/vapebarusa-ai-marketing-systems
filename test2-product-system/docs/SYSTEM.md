# Test 2: AI Product Addition System

> **Data note:** the 10 product names, brands and specs here are SAMPLE data, because the real list and BigCommerce export were not yet received. Swap in the real files in `data/` and re-run.

Flow diagram: [`flow_diagram.svg`](flow_diagram.svg)

## Flow
```mermaid
flowchart LR
  A[10 product names] --> B[Spec extraction: manufacturer only]
  B --> C[Keywords: real tool data]
  C --> D[Original content]
  D --> G1{{Human gate 1: specs + copy}}
  G1 --> E[Images + alt text]
  E --> F[Variants, schema, placement]
  F --> Q[Auto QA]
  Q --> G2{{Human gate 2: Quetext 95%+}}
  G2 --> I[Sandbox CSV import]
```

## How each requirement is covered
| Requirement | How |
|---|---|
| Spec extraction | `prompts/spec_extraction_prompt.md`; null when not stated; `unverified` list blocks guessing (see Apex Mini 5K) |
| Keyword research | `prompts/keyword_prompt.md`; volume/difficulty pulled from Semrush/Ahrefs/Keyword Planner, marked TBD until then (never invented) |
| Original content | `prompts/system_prompt.md`; title, description, 3-5 FAQs, meta, slug, H1/H2s |
| Images | Manufacturer images only; file name pattern `product-flavor-view.jpg`, alt text per image |
| Placement + links | `collections` and `internal_links` per product |
| Schema | Product + FAQPage JSON-LD in `output/schema/` (no fake ratings) |
| Variants | Flavor x nicotine strength rows under one product (`build_import.py`) |
| Import | `output/bigcommerce_import.csv` (Is Visible = N, sandbox only) |
| QA | `src/qa_check.py` (claims, 21+, warning, keywords, meta length, FAQs, alt text, price, unverified specs), `src/plag_check.py`, Quetext |

## Edge cases handled
- **Many flavors:** Voltix Cloud 20K, 6 flavors, 6 variants.
- **Multiple strengths:** Nordic Pulse 15K, 3 flavors x 2 strengths = 6 variants.
- **Little data:** Apex Mini 5K. Missing e-liquid and battery are left out of copy, and QA fails if they appear.
- **State restrictions:** `restricted_states` per product (Brisa Cube 12K and Harbor Max 25K in the sheet). Block promotion and exclude from state-targeted marketing. Needs the real list.

## Run
    python test2-product-system/src/build_import.py
    python test2-product-system/src/qa_check.py
    python test2-product-system/src/plag_check.py

## Product #11 estimate (about 40 minutes)
Spec extraction and manufacturer check 10 min · keywords 5 min · content generation and edit 10 min · images and alt text 5 min · QA, Quetext and approval 10 min.

## Store patterns checked on vapebarusa.com
Product URLs are `/products/<slug>`; collections are `/collections/<name>` (for example `disposable-vape`, `rechargeable-disposable-vape`, `20000-puff-disposable-vapes`, `vapes-under-10`, `fruitia-vape`, `fifty-bar`). Internal links and the CSV Product URL follow these patterns.

## Assumptions and limits
- BigCommerce column names are my best guess; change `COLUMNS` in `build_import.py` to match the client's export.
- Specs, prices and restricted states are sample values, not real. Verify against the manufacturer.
- Quetext cannot be automated here; run it and save the report in `reports/`. `plag_check.py` is only a pre-check.
- Keyword volume and difficulty are TBD until pulled from a real tool.
