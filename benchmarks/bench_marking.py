"""Reproducible benchmark for Medha AI v2 deterministic rubric grader."""
import json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "v2" / "backend"))
from app.services.marking import mark

NS = [100, 500, 1000, 2500, 5000]
RUBRIC = [
    {"id": "p1", "marks": 1, "any": [["ohm's law", "v = ir", "proportional"]]},
    {"id": "p2", "marks": 1, "any": [["current", "resistance"]]},
    {"id": "p3", "marks": 2, "value": {"n": 2.5, "tol": 0.02, "unit": ["a", "amp", "ampere"]}},
]
SAMPLE = "By Ohm's law V = IR, the current through the resistance is I = 10/4 = 2.5 A."

def run():
    rows = []
    for n in NS:
        t0 = time.perf_counter()
        for _ in range(n):
            mark(RUBRIC, SAMPLE)
        ms = (time.perf_counter() - t0) * 1000.0
        rows.append({"n": n, "ms": round(ms, 2), "rate_per_s": round(n / (ms / 1000.0), 1)})
    print(json.dumps(rows, indent=2))

if __name__ == "__main__":
    run()
