"""Automatic QA for completed products. Any FAIL blocks approval. Human still verifies specs against the manufacturer page."""
import csv, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
products = json.loads((ROOT / "data/products_completed.json").read_text())
WARN = "WARNING: This product contains nicotine. Nicotine is an addictive chemical."
HEALTH = ["quit smoking", "stop smoking", "safer", "healthier", "healthy", "cessation", "cure", "harmless", "better for you", "reduce harm", "less harmful"]
YOUTH = ["cartoon", "kids", "teen", "candy", "no cap", "slay"]
ROWS = list(csv.DictReader(open(ROOT / "output/bigcommerce_import.csv")))
fails = 0
def chk(p, name, ok, detail=""):
    global fails
    print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail and not ok else ""))
    fails += (not ok)
for p in products:
    print(f"\n{p['name']}")
    text = (p["description"] + json.dumps(p["faqs"]) + p["meta_description"] + p["title"]).lower()
    s = p["specs"]
    chk(p, "21+ notice", "21+" in p["description"])
    chk(p, "Nicotine warning (exact)", WARN in p["description"])
    chk(p, "No health claims", not [w for w in HEALTH if w in text], str([w for w in HEALTH if w in text]))
    chk(p, "No youth-appealing words", not [w for w in YOUTH if w in text])
    chk(p, "Brand keywords", "vapebarusa.com" in text and "vape online store" in text)
    chk(p, "Meta title <= 60", len(p["meta_title"]) <= 60, str(len(p["meta_title"])))
    chk(p, "Meta description <= 160", len(p["meta_description"]) <= 160, str(len(p["meta_description"])))
    chk(p, "Slug format", re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", p["slug"]) is not None)
    chk(p, "3 to 5 FAQs", 3 <= len(p["faqs"]) <= 5)
    chk(p, "H1 + at least 2 H2s in copy", bool(p["h1"]) and p["description"].count("<h2>") >= 2)
    chk(p, "Images have file name and alt text", all(i["file"] and i["alt"] for i in p["images"]))
    chk(p, "Price sanity (within 20% of sample MSRP)", abs(p["price"] - p["msrp_sample"]) / p["msrp_sample"] <= 0.20)
    if "battery" in p["unverified"]:
        chk(p, "Unverified battery not mentioned", "mah" not in text)
    if "eliquid_ml" in p["unverified"]:
        chk(p, "Unverified e-liquid not mentioned", " ml" not in text)
    n_var = sum(1 for r in ROWS if r["Item"] == "Variant" and r["SKU"].startswith(p["sku"] + "-"))
    chk(p, "Variants are rows of ONE product (flavors x strengths)", n_var == len(s["flavors"]) * len(s["nicotine"]), f"{n_var} variants")
    chk(p, "Spec source recorded", bool(p["spec_source"]))
    chk(p, "Restricted-state field present", "restricted_states" in p)
rows = ROWS
print(f"\nCSV: {sum(r['Item']=='Product' for r in rows)} product rows, {sum(r['Item']=='Variant' for r in rows)} variant rows")
print(f"\n{'ALL PASSED' if not fails else str(fails) + ' FAILED'}")
print("MANUAL: verify every spec on the manufacturer page, run Quetext (95%+), confirm restricted states, approve.")
sys.exit(1 if fails else 0)
