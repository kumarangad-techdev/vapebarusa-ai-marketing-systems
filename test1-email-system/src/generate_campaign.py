"""Step 1-2: brief + copy generation. The AI only DRAFTS. A human approves before anything goes to Klaviyo.
Usage:  export ANTHROPIC_API_KEY=...   then   python src/generate_campaign.py
"""
import json, os, pathlib, sys
import anthropic

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((ROOT / "config/campaign.json").read_text())
system_prompt = (ROOT / "prompts/system_prompt.md").read_text()

# Optional: feed last campaign results back in (learning loop)
learn_file = ROOT / "output/learnings.md"
learnings = learn_file.read_text() if learn_file.exists() else "No learnings yet."

user_msg = f"""Campaign brief:
{json.dumps(cfg, indent=2)}

Learnings from past campaigns:
{learnings}

Write the email copy now. Return JSON only."""

client = anthropic.Anthropic()
resp = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1500,
    system=system_prompt,
    messages=[{"role": "user", "content": user_msg}],
)
text = resp.content[0].text.strip().removeprefix("```json").removesuffix("```").strip()
copy = json.loads(text)

out = ROOT / "output/copy_draft.json"
out.write_text(json.dumps(copy, indent=2))
print(f"Draft saved to {out}")
print(f"Tokens used: in={resp.usage.input_tokens} out={resp.usage.output_tokens}")

# HUMAN APPROVAL GATE 1: copy review
if input("\nHuman review: approve this copy? (yes/no): ").strip().lower() != "yes":
    print("Not approved. Edit output/copy_draft.json or re-run. Nothing was sent.")
    sys.exit(1)
(ROOT / "output/copy_approved.flag").write_text("approved")
print("Copy approved. Next: python src/qa_check.py")
