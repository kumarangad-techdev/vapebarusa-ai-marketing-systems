"""Step 6: automatic QA. Checks copy JSON + HTML template. Any FAIL blocks approval."""
import json, pathlib, re, sys, urllib.request, urllib.error

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((ROOT / "config/campaign.json").read_text())
html = (ROOT / "email/email_template.html").read_text()
copy_path = ROOT / "output/copy_draft.json"
copy = json.loads(copy_path.read_text()) if copy_path.exists() else {}

# Internal notes are not customer-facing, so they are not scanned
customer_copy = {k: v for k, v in copy.items() if k not in ("ab_test_hypothesis", "_note")}
all_text = (html + " " + json.dumps(customer_copy)).lower()
HEALTH = ["quit smoking", "stop smoking", "safer", "healthier", "healthy", "cessation", "cure", "harmless", "better for you"]
YOUTH = ["era", "slay", "no cap", "lit ", "vibes", "serving", "fire ", "cartoon"]
SPAM = ["free!!!", "act now", "100% free", "click here", "urgent", "winner", "$$$"]

results = []
def check(name, ok, detail=""):
    results.append((name, ok, detail))

check("21+ notice present", "21+" in html)
check("Nicotine warning exact text", cfg["required_compliance"]["nicotine_warning"] in html)
check("No health claims", not [w for w in HEALTH if w in all_text], str([w for w in HEALTH if w in all_text]))
check("No youth-appealing words", not [w for w in YOUTH if re.search(r"\b" + w.strip() + r"\b", all_text)])
check("No spam trigger words", not [w for w in SPAM if w in all_text])
check("Unsubscribe link present", "unsubscribe" in html.lower())
imgs = re.findall(r"<img[^>]*>", html)
check("All images have alt text", all(re.search(r'alt="[^"]+"', i) for i in imgs), f"{len(imgs)} images")
links = re.findall(r'href="(https?://[^"]+)"', html)
check("All store links have UTM tags", all("utm_source=" in l for l in links if "vapebarusa.com" in l))
check("Current price shown", f"{cfg['product']['new_price']}" in html)
if not cfg["product"].get("show_was_price"):
    was = [f"{cfg['product']['brief_old_price']}", f"{cfg['product']['store_was_price']}"]
    check("No unconfirmed was-price shown", not [w for w in was if w in html], str(was))
check("Product link matches config", cfg["product"]["url"] in html)
check("No 'Fiftybar' typo (store uses 'Fifty Bar')", "fiftybar" not in all_text)
check("Width 600px (mobile-safe layout)", "max-width:600px" in html.replace(" ", ""))
if copy:
    check("Subject A under 50 chars", len(copy["subject_a"]) < 50, str(len(copy["subject_a"])))
    check("Subject B under 50 chars", len(copy["subject_b"]) < 50, str(len(copy["subject_b"])))
    check("Preview text under 90 chars", len(copy["preview_text"]) < 90)

placeholders = [p for p in ("LOGO_URL", "PRODUCT_IMAGE_URL") if p in html]
STRICT = "--strict" in sys.argv
if placeholders:
    print(("FAIL  " if STRICT else "WARN  ") + f"Placeholder image URLs still in template: {placeholders}")
if "--online" in sys.argv:
    for l in sorted(set(links)):
        try:
            code = urllib.request.urlopen(urllib.request.Request(l, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).status
        except urllib.error.HTTPError as e:
            code = e.code
        except Exception as e:
            code = str(e)
        check(f"Link is live ({l[:60]}...)", code == 200, str(code))
failed = 1 if (STRICT and placeholders) else 0
for name, ok, detail in results:
    print(("PASS  " if ok else "FAIL  ") + name + (f"  [{detail}]" if detail and not ok else ""))
    failed += (not ok)
print(f"\n{sum(ok for _,ok,_ in results)}/{len(results)} checks passed")
print("MANUAL (human) checks still needed: mobile preview in Klaviyo, test send to 3 inboxes, restricted-state list, final approval.")
sys.exit(1 if failed else 0)
