# Test 1: AI Email Marketing System

**Description:** AI-assisted email marketing system for VapeBarUSA.com. Takes one campaign from idea to a send-ready Klaviyo draft,
with built-in 21+ compliance checks and human approval gates. The AI drafts; a person approves. Nothing is sent automatically.

## Flow
Idea -> Brief (prompt) -> Copy (AI, JSON) -> **Human approval #1** -> HTML design -> Auto QA (`qa_check.py`) -> Segments + timing ->
**Human approval #2** (Klaviyo preview + test send) -> Human schedules in Klaviyo -> Results -> `output/learnings.md` -> next brief.

## Run
    pip install -r test1-email-system/requirements.txt
    python test1-email-system/src/generate_campaign.py   # draft copy + approval gate
    python test1-email-system/src/qa_check.py            # compliance and technical QA

Set `GOOGLE_API_KEY` in your environment before running the campaign generator:

- Windows PowerShell: `$env:GOOGLE_API_KEY="your_key"`
- macOS/Linux: `export GOOGLE_API_KEY=your_key`
- Or create `test1-email-system/.env` with `GOOGLE_API_KEY=your_key` (this file is git-ignored).

## Assumptions (to confirm with ZadaZada)
- Nicotine warning text uses the standard FDA wording. Confirm exact wording.
- Restricted states list not provided. Must be added before send.
- Only 3 past campaigns with no per-campaign mapping, so learnings are directional only.
- Segments are built in Klaviyo from the sample lists; unengaged (>120 days) are suppressed and handled in a separate win-back flow.
