"""Quick local originality check (6-word shingle overlap). Put competitor page text in data/competitor_text/<slug>.txt.
This is a pre-check only. The official score must come from Quetext; save those reports in reports/."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
def shingles(t, n=6):
    w = re.findall(r"[a-z0-9']+", re.sub(r"<[^>]+>", " ", t.lower()))
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}
for p in json.loads((ROOT / "data/products_completed.json").read_text()):
    mine = shingles(p["description"] + " " + " ".join(f["q"] + " " + f["a"] for f in p["faqs"]))
    f = ROOT / f"data/competitor_text/{p['slug']}.txt"
    if not f.exists():
        print(f"{p['name']}: no competitor text saved. Run Quetext manually."); continue
    overlap = len(mine & shingles(f.read_text())) / max(1, len(mine))
    score = 100 * (1 - overlap)
    print(f"{p['name']}: local originality {score:.1f}% ({'OK' if score >= 95 else 'REWRITE'})")
