"""Each student gets their own unknown each day, so results cannot be copied. The answer is checked here."""
from __future__ import annotations

import hashlib
import random
from datetime import date

from fastapi import HTTPException

G = {"Earth": 9.81, "Mars": 3.72, "Moon": 1.62, "Neptune": 11.15}


def _rng(lab: str, user: str, day: date) -> random.Random:
    return random.Random(hashlib.sha256(f"{lab}|{user}|{day}".encode()).digest())


def setup(lab: str, user: str, day: date) -> dict:
    r = _rng(lab, user, day)
    if lab == "titration":  # 25.0 cm³ of unknown NaOH in the flask, acid of known strength in the burette
        acid = 0.100
        titre = r.randint(170, 280) / 10
        return {"acid": acid, "flask": 25.0, "base": round(acid * titre / 25.0, 5)}
    if lab == "pendulum":
        return {"g": G[r.choice(list(G))]}
    if lab == "circuit":
        return {"r": r.choice([15, 22, 27, 33, 39, 47])}
    if lab == "lens":
        return {"f": r.choice([8, 10, 12, 15])}
    if lab == "projectile":
        return {"v": r.choice([14, 16, 18, 20, 22]), "g": 9.81}
    raise HTTPException(404, "Lab not found.")


def expected(lab: str, x: dict) -> tuple[float, float]:
    """(true value, accepted relative error): wide enough for honest measuring, too tight for guessing."""
    return {"titration": (x.get("base"), .02), "pendulum": (x.get("g"), .05), "circuit": (x.get("r"), .05), "lens": (x.get("f"), .05), "projectile": (x.get("v"), .05)}[lab]


def check(lab: str, user: str, day: date, value: float) -> dict:
    true, tol = expected(lab, setup(lab, user, day))
    err = abs(value - true) / true
    return {"ok": err <= tol, "error_pct": round(100 * err, 1) if err <= .5 else None}
