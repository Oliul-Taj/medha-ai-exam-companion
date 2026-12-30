#!/usr/bin/env python3
"""Medha AI rubric marking vs two simple baselines on the same hand-labelled answers.

Baselines (what a plain auto-grader does):
  exact match   - full marks only if the answer is the model answer, otherwise 0.
  keyword match - marks = share of the model answer's content words found in the answer, times full marks.

Input: benchmarks/labelled_answers.csv (question_id, answer, marks), labelled by hand against each rubric.
Usage: python3 benchmarks/compare_marking.py
"""
import csv, json, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "v2" / "backend"))
from app.services.marking import mark, normal  # noqa: E402
from app.content.questions import WRITTEN  # noqa: E402

Q = {q["id"]: q for q in WRITTEN}
STOP = set("the a an of to is are and or in on at it its so for with by be as that this from there their they them "
           "then than when which what each more most has have had was were will would can into not no".split())


def content_words(text):
    return {w for w in re.findall(r"[a-z0-9./^-]+", normal(text)) if w not in STOP and len(w) > 1}


def exact_match(q, answer):
    return q["marks"] if normal(answer).strip(" .") == normal(q["en"]["model"]).strip(" .") else 0


def keyword_match(q, answer):
    model = content_words(q["en"]["model"])
    share = len(model & content_words(answer)) / len(model) if model else 0
    return round(q["marks"] * share)


def medha(q, answer):
    pts, _ = mark(q["rubric"], answer)
    return sum(p["marks"] for p in pts if p["got"])


def main():
    rows = list(csv.DictReader(open(ROOT / "benchmarks" / "labelled_answers.csv", encoding="utf-8")))
    methods = {"Medha AI rubric marking": medha, "Exact match": exact_match, "Keyword match": keyword_match}
    res = {}
    for name, fn in methods.items():
        exact = within1 = 0
        err = 0
        t0 = time.perf_counter()
        for r in rows:
            got, want = fn(Q[r["question_id"]], r["answer"]), int(r["marks"])
            exact += got == want
            within1 += abs(got - want) <= 1
            err += abs(got - want)
        dt = time.perf_counter() - t0
        res[name] = {"answers": len(rows), "exact_mark_matches": exact,
                     "exact_mark_agreement_pct": round(100 * exact / len(rows), 1),
                     "within_1_mark_pct": round(100 * within1 / len(rows), 1),
                     "mean_abs_error_marks": round(err / len(rows), 2),
                     "ms_for_all_answers": round(dt * 1000, 2)}
    (ROOT / "benchmarks" / "compare_marking_results.json").write_text(json.dumps(res, indent=2))
    print(f"{len(rows)} hand-labelled answers to {len({r['question_id'] for r in rows})} written questions")
    print(f"{'method':28}{'exact mark':>12}{'within 1':>10}{'mean error':>12}")
    for name, v in res.items():
        print(f"{name:28}{str(v['exact_mark_agreement_pct']) + '%':>12}{str(v['within_1_mark_pct']) + '%':>10}{v['mean_abs_error_marks']:>12}")


if __name__ == "__main__":
    main()
