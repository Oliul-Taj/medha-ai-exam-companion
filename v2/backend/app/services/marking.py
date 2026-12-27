"""Marks typed answers against a rubric, point by point, with the evidence for each mark.

A rubric point looks like {"id", "marks", "en", "bn", "any": [[...], [...]], "value": {"n", "tol", "unit": [...]}}.
``any`` holds groups of phrases: every group needs one hit. ``value`` needs the number (and a unit when given).
The engine is deliberately literal. When a decent-length answer misses points it lowers its confidence
and asks for a teacher instead of insisting the student is wrong.
"""
from __future__ import annotations

import re
import unicodedata

REVIEW_BELOW = 0.7
_TR = str.maketrans("০১২৩৪৫৬৭৮৯⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉−–×·÷", "012345678901234567890123456789--**/")
_SCI = re.compile(r"(?<![\w.])(-?\d+(?:\.\d+)?)\s*(?:\*|x)\s*10\s*\^?\s*(-?\d+)")
_NUM = re.compile(r"(?<![\w.^])-?\d+(?:\.\d+)?(?:e-?\d+)?")


def normal(text: str) -> str:
    # Powers are marked before translation so "ms⁻²" becomes "ms^-2", not "ms-2".
    text = re.sub(r"([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: "^" + m[1].replace("⁻", "-"), text)
    text = unicodedata.normalize("NFC", text).translate(_TR).lower()
    text = re.sub(r"(?<=\d),(?=\d{2,3}\b)", "", text)
    return re.sub(r"\s+", " ", text)


def numbers(text: str) -> list[tuple[float, int, int]]:
    """(value, start, end) for plain and scientific-notation numbers."""
    out, spans = [], []
    for m in _SCI.finditer(text):
        out.append((float(m[1]) * 10 ** int(m[2]), m.start(), m.end()))
        spans.append((m.start(), m.end()))
    out += [(float(m[0]), m.start(), m.end()) for m in _NUM.finditer(text) if not any(a <= m.start() < b for a, b in spans)]
    return out


def _phrase(text: str, phrase: str) -> tuple[int, int] | None:
    p = normal(phrase)
    pat = re.escape(p).replace(r"\ ", r"\s*") if re.search(r"[=*/^]", p) else r"(?<!\w)" + re.escape(p)
    for m in re.finditer(pat, text):
        if not re.search(r"(\bnot|n't|\bnever)\s+(\w+\s+)?$", text[:m.start()]):  # "energy is not conserved" earns nothing
            return m.span()
    return None


def _value(text: str, spec: dict) -> tuple[str, tuple[int, int] | None]:
    bare = None
    for v, a, b in numbers(text):
        if abs(v - spec["n"]) <= max(abs(spec["n"]) * spec.get("tol", 0.01), 1e-12):
            units = spec.get("unit")
            tail = text[b:b + 14].lstrip()
            if not units or any(re.match(re.escape(normal(u)) + r"(?![a-z])", tail) for u in units):
                return "hit", (a, b)
            bare = bare or (a, b)
    return ("no_unit", bare) if bare else ("miss", None)


def mark(rubric: list[dict], answer: str) -> tuple[list[dict], float]:
    text, points = normal(answer), []
    for p in rubric:
        spans, ok, hint = [], True, None
        for group in p.get("any", []):
            hit = next((s for s in (_phrase(text, x) for x in group) if s), None)
            ok = ok and hit is not None
            spans += [hit] if hit else []
        if "value" in p:
            state, span = _value(text, p["value"])
            ok = ok and state == "hit"
            spans += [span] if span else []
            hint = "unit" if state == "no_unit" else None
        evidence = text[max(0, min(a for a, _ in spans) - 18):max(b for _, b in spans) + 18].strip() if spans else ""
        points.append({"id": p["id"], "marks": p["marks"], "got": ok, "evidence": evidence[:140], "hint": hint, "partial": bool(spans) and not ok})
    missed = [p for p in points if not p["got"]]
    words = len(re.findall(r"\w+", text))
    if not missed:
        conf = 0.95
    elif words < 4:
        conf = 0.95  # nothing written: a zero is certain
    else:  # the more they wrote beyond what was matched, the likelier we misread them
        conf = 0.9 - 0.3 * len(missed) / len(points) - 0.12 * sum(p["partial"] and not p["hint"] for p in missed) - (0.15 if words > 12 * (len(points) - len(missed) + 1) else 0)
    return points, round(max(0.2, conf), 2)
