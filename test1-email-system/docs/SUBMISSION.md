# Test 1 Submission: AI Email Marketing System

**Campaign:** Strawberry Shortcake Fruitia x Fifty Bar 20K, now $16.99
**Tools:** Claude (copy, brief), Python (QA + learning scripts), Klaviyo (build, test, schedule), GitHub Actions (auto QA on every change).
Why: Claude follows long rule lists well, Python checks are deterministic (a rule check should not depend on an LLM), Klaviyo is the store's ESP.

Flow diagram: [`flow_diagram.svg`](flow_diagram.svg)

## 1. Brief
| Field | Value |
|---|---|
| Goal | Orders of the Fruitia x Fifty Bar 20K at its current $16.99 price |
| Audience | Adults 21+, engaged in last 120 days |
| Offer | Now $16.99 (was-price not shown, see Data check) |
| Message | One product, one price, one button |
| Tone | Friendly "we/you", adult, plain. No slang |
| Must include | 21+ notice, nicotine warning, VapeBarUSA.com |
| Must avoid | Health or quit claims, youth-appealing words, invented specs |
| Success | Beat averages: open 38.77%, CTR 2.23%, placed order 0.51% |

## 2. Copy
- **Subject A (price-led):** Fruitia Strawberry Shortcake is now $16.99
- **Subject B (flavor-led):** Strawberry and cake notes, in a 20K device
- **Preview:** Now $16.99 at VapeBarUSA.com. Adults 21+ only.
- **Hypothesis:** A wins on opens. Pick the winner on click rate and orders.
- Body copy and CTA: see `output/copy_draft.json` and `email/email_template.html`.

## 3. Design
`email/email_template.html`: 600px table layout (works in Gmail/Outlook), dark brown + cream to match the past campaigns, pill CTA buttons, 21+ banner on top, warning in footer, alt text on every image.
Designer notes: swap `LOGO_URL` and `PRODUCT_IMAGE_URL` (use the real logo and a manufacturer product image, 1120px wide for retina). Keep hero image under 200 KB.

## 4. Segmentation
| Rule | Who | Why |
|---|---|---|
| Send | Engaged 120D AND Active on site | Warmest, likely to order |
| Send | Engaged 120D AND Potential Purchasers | Have not bought yet, price drop is the nudge |
| Exclude | Recent Purchasers - 7 Days | Just bought, discount would annoy them |
| Exclude | Not engaged in 120 days | Protects sender reputation; they go to a separate win-back flow, never this blast |
| Exclude | Restricted-state subscribers | Compliance. List not provided, see assumptions |
| Exclude | Anyone not age-verified 21+ | Compliance |
Product preference: if list data shows flavor preference, put fruit/dessert-flavor fans in a first send wave. 50/50 split for subject A/B on the first 20%, winner goes to the rest after 4 hours.

## 5. Send timing
**Thursday, 11:00 AM recipient local time.** Reason: mid-week mid-morning is a common high-attention slot for retail email and avoids Monday inbox pile-ups and weekend sends. This is an assumption because no send-time data was given. Next campaign tests Tuesday 7:00 PM against it.

## 6. QA checklist
Automatic (`src/qa_check.py`, also runs on GitHub push):
- [x] 21+ notice present
- [x] Nicotine warning exact text
- [x] No health claims
- [x] No youth-appealing words
- [x] No spam trigger words
- [x] Unsubscribe link present
- [x] Alt text on all images
- [x] UTM on all store links
- [x] Price matches brief
- [x] 600px mobile-safe layout
- [x] Subject under 50 chars, preview under 90

Manual (person signs off, in Klaviyo):
- [ ] Mobile and desktop preview (iPhone, Gmail app, Outlook)
- [ ] Dark mode preview
- [ ] Click every link; product page is live and price is $16.99 (run `python src/qa_check.py --online --strict`)
- [ ] Test send to 3 inboxes, check spam folder
- [ ] Restricted-state suppression confirmed
- [ ] Segment size looks right
- [ ] Warning text confirmed by compliance owner
- [ ] Approver name + date: ____________

## 7. Learning loop
After 48 hours, export results to CSV and run `python src/learn.py output/results.csv`. It compares to benchmarks and writes `output/learnings.md`, which `generate_campaign.py` feeds into the next brief. A person reviews it first. With only 3 past campaigns (and 0% orders on two), learnings are directional only, so we change one variable per campaign.

## 8. Time and cost per campaign
| Step | Time |
|---|---|
| Brief + copy (AI + human edit) | 10 min |
| Design (template swap) | 10 min |
| QA (auto + manual) | 10 min |
| Klaviyo setup, test send, schedule | 15 min |
| **Total** | **about 45 min** (vs roughly 3 to 4 hours manually, my estimate) |
AI cost: about 2k tokens in and 0.6k out per run, a few cents. The script prints the real token count; I will report the measured number after running it.

## 9. Where it can fail and how to catch it
| Risk | Catch |
|---|---|
| Restricted-state list missing or outdated | Hard exclusion segment; compliance owner confirms before Gate 2 |
| AI invents specs or wrong price | Prompt forbids it; QA checks price; human checks product page |
| Slang or youth-appealing words slip in | Banned-word check; human read at Gate 1 |
| Price drop ends before send | Re-check product page price at Gate 3 |
| ESP or inbox providers flag nicotine content | Test send to 3 inboxes; check Klaviyo deliverability |
| Keyword check misses a health claim in new wording | Human review at both gates; list grows from every review |
| Small data leads to wrong learnings | Warning in learn.py; one variable per test |

## Data check against the live store
- **Link:** the assignment URL used `fiftybar` and returns a 404. The live page is `/products/strawberry-shortcake-fruitia-x-fifty-bar-20k` (found via the Fruitia Vape collection). QA now has an `--online` link check so this is caught automatically.
- **Price:** product page shows Now $16.99, which matches the brief. It shows Was $24.99, while the brief says $21.99. To avoid a mismatch between email and page, the email shows only $16.99. Question sent to the client.
- **Warning text:** the store footer uses "WARNING: This product contains nicotine. Nicotine is an addictive chemical.", the same wording used here.
- **Product name:** the store writes "Fruitia X Fifty Bar 20K"; the email uses "Fruitia x Fifty Bar 20K".

## Assumptions
Nicotine warning matches the store footer. Was-price to show is pending client answer. Restricted states unknown. Send time not data-backed. No per-campaign mapping for past results.
