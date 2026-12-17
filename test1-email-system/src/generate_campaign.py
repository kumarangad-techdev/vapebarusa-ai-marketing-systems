"""Step 1-2: brief + copy generation. The AI only DRAFTS. A human approves before anything goes to Klaviyo.
Usage:  set GOOGLE_API_KEY first, then run python src/generate_campaign.py
"""
import json, os, pathlib, sys, time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError

ROOT = pathlib.Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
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

api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    raise SystemExit("Set GOOGLE_API_KEY to your Google AI Studio API key before running.")

client = genai.Client(api_key=api_key)
models = [
    os.environ.get("GOOGLE_MODEL", "gemini-4-hydrogen"),
    "gemini-4-neon",
]
models = list(dict.fromkeys(models))
config = types.GenerateContentConfig(
    system_instruction=system_prompt,
    max_output_tokens=2048,
    response_mime_type="application/json",
    thinking_config=types.ThinkingConfig(thinking_level="LOW"),
)

resp = None
for model_index, model in enumerate(models):
    try:
        resp = client.models.generate_content(
            model=model,
            contents=user_msg,
            config=config,
        )
        break
    except ClientError as exc:
        if exc.code == 429:
            raise RuntimeError(
                "Google API quota exhausted (429 RESOURCE_EXHAUSTED). "
                "This key/project has no available Free Tier quota for "
                f"{model}. Check AI Studio quota/billing or retry after "
                "the quota reset."
            ) from exc
        raise
    except ServerError as exc:
        if exc.code != 503:
            raise
        if model_index < len(models) - 1:
            print(
                f"{model} is unavailable (503). Trying "
                f"{models[model_index + 1]}..."
            )
            time.sleep(2)

if resp is None:
    raise RuntimeError(
        "Google Gemini models are unavailable due to 503 capacity errors. "
        "Please retry later."
    )
text = (getattr(resp, "text", None) or "").strip()
if not text:
    candidates = getattr(resp, "candidates", None) or []
    finish_reason = getattr(candidates[0], "finish_reason", None) if candidates else None
    raise RuntimeError(
        "Google Gemini returned an empty response "
        f"(finish_reason={finish_reason})."
    )

text = text.removeprefix("```json").removesuffix("```").strip()
copy = json.loads(text)

out = ROOT / "output/copy_draft.json"
out.write_text(json.dumps(copy, indent=2))
print(f"Draft saved to {out}")
usage = resp.usage_metadata
if usage:
    print(
        "Tokens used: "
        f"in={usage.prompt_token_count} out={usage.candidates_token_count}"
    )

# HUMAN APPROVAL GATE 1: copy review
if input("\nHuman review: approve this copy? (yes/no): ").strip().lower() != "yes":
    print("Not approved. Edit output/copy_draft.json or re-run. Nothing was sent.")
    sys.exit(1)
(ROOT / "output/copy_approved.flag").write_text("approved")
print("Copy approved. Next: python src/qa_check.py")
