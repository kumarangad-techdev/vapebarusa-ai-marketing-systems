# vapebarusa-ai-marketing-systems

AI-assisted systems for VapeBarUSA.com: (1) email campaign system for Klaviyo, (2) SEO-ready product addition system for BigCommerce.
Compliance checks (21+, no health claims, state restrictions) are built in, and a person approves every step. The AI drafts; it never sends or publishes.

![QA](https://github.com/OWNER/REPO/actions/workflows/qa.yml/badge.svg)

| Test | Folder | Status |
|------|--------|--------|
| 1. Email marketing | [`test1-email-system/`](test1-email-system/) | Built. 11 automatic QA checks + 8 manual checks |
| 2. Product addition | [`test2-product-system/`](test2-product-system/) | Built on sample data (3 of 10 completed). Real inputs pending |

## Test 1 flow
```mermaid
flowchart LR
  A[Idea] --> B[Brief]
  B --> C[Copy A/B]
  C --> G1{{Human gate 1: copy}}
  G1 --> D[HTML design]
  D --> E[Segments + timing]
  E --> F[Auto QA]
  F --> G2{{Human gate 2: preview + test send}}
  G2 --> G3{{Human schedules in Klaviyo}}
  G3 --> R[Results]
  R --> L[Learning loop]
  L -.-> B
```
Full write-up: [`test1-email-system/docs/SUBMISSION.md`](test1-email-system/docs/SUBMISSION.md) · Diagram: [`flow_diagram.svg`](test1-email-system/docs/flow_diagram.svg)

## Design principles
1. **Rules in code, not in prompts alone.** Compliance is checked by scripts, so it does not depend on the AI remembering.
2. **Human gates.** AI never sends or publishes.
3. **State assumptions.** Every assumption is written down.
4. **Fail loudly.** Any failed check blocks approval.

## Shared compliance rules
Adults 21+ only. Nicotine warning wherever a product appears. No health or quit-smoking claims. No promotion to states where a product cannot ship.

## Tools
Claude (LLM), Python (QA + learning scripts), Klaviyo, BigCommerce, GitHub Actions.
