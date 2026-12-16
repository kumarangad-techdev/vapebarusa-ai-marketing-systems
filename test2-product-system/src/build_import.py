"""Builds BigCommerce CSV, JSON-LD schema and the 10-product sheet from data/products_completed.json.
Column names are in COLUMNS: adjust them to match the 2-product BigCommerce export the client provides."""
import csv, json, pathlib, itertools, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
products = json.loads((ROOT / "data/products_completed.json").read_text())
BASE = "https://vapebarusa.com"
COLUMNS = ["Item", "Name", "Type", "SKU", "Options", "Price", "Brand", "Category", "Description",
           "Page Title", "Meta Description", "Product URL", "Search Keywords",
           "Product Image File - 1", "Product Image Description - 1", "Product Image File - 2", "Product Image Description - 2",
           "Is Visible", "Sample Note"]

def abbr(s): return "".join(w[:3].upper() for w in re.split(r"\W+", s) if w)

rows = []
for p in products:
    imgs = p["images"] + [{"file": "", "alt": ""}] * 2
    rows.append({"Item": "Product", "Name": p["title"], "Type": "physical", "SKU": p["sku"], "Options": "",
                 "Price": p["price"], "Brand": p["brand"], "Category": ";".join(p["collections"]), "Description": p["description"],
                 "Page Title": p["meta_title"], "Meta Description": p["meta_description"], "Product URL": f"/products/{p['slug']}/",
                 "Search Keywords": ",".join([p["primary_keyword"]] + p["secondary_keywords"]),
                 "Product Image File - 1": imgs[0]["file"], "Product Image Description - 1": imgs[0]["alt"],
                 "Product Image File - 2": imgs[1]["file"], "Product Image Description - 2": imgs[1]["alt"],
                 "Is Visible": "N", "Sample Note": "SANDBOX: not live"})
    for fl, ni in itertools.product(p["specs"]["flavors"], p["specs"]["nicotine"]):
        rows.append({"Item": "Variant", "SKU": f"{p['sku']}-{abbr(fl)}-{ni.strip('%')}",
                     "Options": f"Flavor={fl}|Nicotine Strength={ni}", "Price": p["price"]})
    # JSON-LD: Product + FAQPage (no fake ratings)
    schema = [{"@context": "https://schema.org", "@type": "Product", "name": p["title"], "brand": {"@type": "Brand", "name": p["brand"]},
               "sku": p["sku"], "image": [f"{BASE}/images/{i['file']}" for i in p["images"]],
               "description": re.sub(r"<[^>]+>", " ", p["meta_description"]),
               "offers": {"@type": "Offer", "priceCurrency": "USD", "price": str(p["price"]),
                          "availability": "https://schema.org/InStock", "url": f"{BASE}/products/{p['slug']}"}},
              {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in p["faqs"]]}]
    (ROOT / f"output/schema/{p['slug']}.json").write_text(json.dumps(schema, indent=2))

with open(ROOT / "output/bigcommerce_import.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLUMNS); w.writeheader(); w.writerows(rows)

# 10-product sheet
done = {p["id"]: p for p in products}
with open(ROOT / "data/products_input.csv") as f, open(ROOT / "output/products_sheet.csv", "w", newline="") as o:
    w = csv.writer(o)
    w.writerow(["id", "product", "primary_keyword", "secondary_keywords", "volume", "difficulty", "meta_title", "meta_description", "url_slug", "collection", "restricted_states", "status"])
    for r in csv.DictReader(f):
        d = done.get(int(r["id"]))
        slug = d["slug"] if d else re.sub(r"[^a-z0-9]+", "-", r["product_name"].lower()).strip("-") + "-disposable-vape"
        mt = d["meta_title"] if d else f"{r['product_name']} Disposable Vape | VapeBarUSA.com"
        md = d["meta_description"] if d else f"Shop the {r['product_name']} at VapeBarUSA.com, your Vape Online Store. Adults 21+ only."
        w.writerow([r["id"], r["product_name"], r["primary_keyword"], r["secondary_keywords"], r["keyword_volume"], r["keyword_difficulty"],
                    mt, md, slug, r["collection"], r["restricted_states_sample"], r["status"] if d else "DRAFT (AI to refine)"])
print(f"Wrote {len(rows)} CSV rows ({len(products)} products), schema files, and sheet.")
