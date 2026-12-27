"""Finds the study notes that fit a question (BM25), so the tutor stays on the syllabus and can cite."""
from __future__ import annotations

import math
import re
from collections import Counter

from app.content.notes import NOTES

_STOP = set("a an the is are was of to in on for and or how what why when does do i we it this that with my me can you explain tell about কি কী কেন কিভাবে কীভাবে এর ও এবং আমি আমাকে বলো বলুন হয় করে".split())


def _words(t: str) -> list[str]:
    return [re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 and w.isascii() else w for w in re.findall(r"[\w\u0980-\u09ff]+", t.lower()) if w not in _STOP]


_DOCS = [Counter(_words(" ".join([n["topic_en"]] * 3 + [n["topic_bn"]] * 3 + n["also"] * 2 + [n["en"], n["bn"]]))) for n in NOTES]
_DF = Counter(w for d in _DOCS for w in d)
_AVG = sum(sum(d.values()) for d in _DOCS) / len(_DOCS)


def search(query: str, k: int = 2) -> list[dict]:
    scores = []
    for n, d in zip(NOTES, _DOCS):
        size = sum(d.values())
        s = sum(math.log(1 + (len(_DOCS) - _DF[w] + .5) / (_DF[w] + .5)) * d[w] * 2.2 / (d[w] + 1.2 * (.25 + .75 * size / _AVG)) for w in set(_words(query)) if w in d)
        scores.append((s, n))
    scores.sort(key=lambda x: -x[0])
    return [n for s, n in scores[:k] if s > 1.4 and s > scores[0][0] * .45]
