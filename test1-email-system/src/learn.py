"""Step 8: learning loop. Reads results.csv, compares to benchmarks, writes output/learnings.md for the next brief.
CSV columns: campaign,subject,send_time,open_rate,ctr,placed_order_rate,recipients
Usage: python src/learn.py output/results.csv
"""
import csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
bench = json.loads((ROOT / "config/campaign.json").read_text())["benchmarks"]
rows = list(csv.DictReader(open(sys.argv[1])))
lines = ["# Learnings (auto-generated, human must review)\n"]
for r in rows:
    d = {k: float(r[k]) - bench[k] for k in ("open_rate", "ctr", "placed_order_rate")}
    lines.append(f"- **{r['campaign']}** (subject: {r['subject']}, sent {r['send_time']}): "
                 f"open {r['open_rate']}% ({d['open_rate']:+.2f} vs avg), CTR {r['ctr']}% ({d['ctr']:+.2f}), "
                 f"orders {r['placed_order_rate']}% ({d['placed_order_rate']:+.2f}).")
best = max(rows, key=lambda r: float(r["placed_order_rate"]) * 100 + float(r["ctr"]))
lines.append(f"\nBest by orders then CTR: **{best['campaign']}**. Reuse its angle in the next brief as a hypothesis, not a rule.")
if len(rows) < 10:
    lines.append("\nWARNING: fewer than 10 campaigns. Results are directional only; keep A/B testing one variable at a time.")
(ROOT / "output/learnings.md").write_text("\n".join(lines))
print("\n".join(lines))
