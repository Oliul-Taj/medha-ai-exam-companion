#!/usr/bin/env python3
"""Chart for benchmarks/compare_marking.py. Usage: python3 benchmarks/plot_compare_marking.py"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
res = json.loads((ROOT / "benchmarks" / "compare_marking_results.json").read_text())
names = list(res)
x = range(len(names))
fig, ax = plt.subplots(figsize=(8, 4.2))
w = 0.38
b1 = ax.bar([i - w / 2 for i in x], [res[n]["exact_mark_agreement_pct"] for n in names], w, label="exact mark", color="#2e7d32")
b2 = ax.bar([i + w / 2 for i in x], [res[n]["within_1_mark_pct"] for n in names], w, label="within 1 mark", color="#90a4ae")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{b.get_height():.1f}%", ha="center", va="bottom", fontsize=9)
ax.set_xticks(list(x), ["Medha AI\nrubric marking", "Exact match\nbaseline", "Keyword match\nbaseline"])
ax.set_ylabel("agreement with hand marks (%)")
ax.set_ylim(0, 115)
ax.set_title(f"Marking agreement on {res[names[0]]['answers']} hand-labelled answers to 6 written questions")
ax.legend(loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(ROOT / "assets" / "compare-marking.png", dpi=130)
print("wrote assets/compare-marking.png")
