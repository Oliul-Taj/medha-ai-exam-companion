"""Plans, quotas, XP, streaks, mastery and what to practise next."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core import audit
from app.core.database import utcnow
from app.models import Attempt, Question, Student, Usage, Xp

PLANS = {
    "free": {"price": 0, "days": 0, "tutor": 10, "mark": 2, "en": "Free", "bn": "ফ্রি"},
    "pro": {"price": 299, "days": 30, "tutor": 60, "mark": 15, "en": "Pro", "bn": "প্রো"},
    "olevel": {"price": 899, "days": 30, "tutor": 120, "mark": 40, "en": "O Level Pro", "bn": "ও লেভেল প্রো"},
}
GAPS = [1, 3, 7, 21]  # days until a question returns after 0, 1, 2, 3+ right answers in a row


def today() -> date:
    return datetime.now(ZoneInfo("Asia/Dhaka")).date()


def plan_of(s: Student) -> str:
    return s.plan if s.plan != "free" and s.plan_until and s.plan_until > utcnow() else "free"


def quota(db: Session, s: Student) -> dict:
    p, used = PLANS[plan_of(s)], {u.kind: u.count for u in db.scalars(select(Usage).where(Usage.user_id == s.user_id, Usage.day == today()))}
    return {k: {"limit": p[k], "left": max(0, p[k] - used.get(k, 0))} for k in ("tutor", "mark")}


def spend(db: Session, s: Student, kind: str) -> None:
    """Counts first, inside the lock, so parallel requests cannot slip past the limit."""
    audit.lock(db)
    row = db.get(Usage, (s.user_id, today(), kind), populate_existing=True)
    limit = PLANS[plan_of(s)][kind]
    if row and row.count >= limit:
        raise HTTPException(429, {"code": "quota", "message": f"You have used today's {limit} {'questions to the tutor' if kind == 'tutor' else 'written answers'}. More tomorrow, or see the plans."})
    if row:
        row.count += 1
    else:
        db.add(Usage(user_id=s.user_id, day=today(), kind=kind, count=1, cost_paisa=0))
    db.flush()


def add_cost(db: Session, s: Student, kind: str, paisa: int) -> None:
    db.execute(update(Usage).where(Usage.user_id == s.user_id, Usage.day == today(), Usage.kind == kind).values(cost_paisa=Usage.cost_paisa + paisa))


def award(db: Session, user_id: str, key: str, amount: int) -> int:
    """One award per key, however often the request is repeated."""
    if amount <= 0 or db.scalar(select(Xp.id).where(Xp.user_id == user_id, Xp.key == key)):
        return 0
    db.add(Xp(user_id=user_id, key=key, amount=amount, day=today()))
    db.flush()
    return amount


def streak(db: Session, user_id: str) -> int:
    days = set(db.scalars(select(Xp.day).where(Xp.user_id == user_id).distinct()))
    d = today() if today() in days else today() - timedelta(days=1)  # today still counts as open
    n = 0
    while d in days:
        n, d = n + 1, d - timedelta(days=1)
    return n


def xp_total(db: Session, user_id: str, since: date | None = None) -> int:
    q = select(func.coalesce(func.sum(Xp.amount), 0)).where(Xp.user_id == user_id)
    return db.scalar(q.where(Xp.day >= since) if since else q)


def mastery(db: Session, user_id: str) -> dict[tuple[str, str], dict]:
    """Recent answers weigh more; topics with few answers stay near the middle."""
    out: dict[tuple[str, str], dict] = defaultdict(lambda: {"s": 1.0, "w": 2.0, "n": 0})
    for a in db.scalars(select(Attempt).where(Attempt.user_id == user_id).order_by(Attempt.at)):
        t = out[(a.subject, a.topic)]
        t["s"], t["w"], t["n"] = t["s"] * .85 + a.score, t["w"] * .85 + 1, t["n"] + 1
    return {k: {"score": round(v["s"] / v["w"], 2), "answers": v["n"]} for k, v in out.items()}


def pick(db: Session, s: Student, subject: str, topic: str, count: int) -> list[Question]:
    """Due repeats first, then unseen questions from the weakest topics."""
    pool = [q for q in db.scalars(select(Question).where(Question.status == "live", Question.kind == "mcq", Question.subject == subject)) if s.level in q.levels and (not topic or q.topic == topic)]
    seen: dict[str, tuple[datetime, int]] = {}
    for a in db.scalars(select(Attempt).where(Attempt.user_id == s.user_id, Attempt.subject == subject).order_by(Attempt.at)):
        run = seen.get(a.question_id, (a.at, 0))[1]
        seen[a.question_id] = (a.at, run + 1 if a.score >= 1 else 0)
    m, now = mastery(db, s.user_id), utcnow()

    def rank(q: Question):
        level = m.get((q.subject, q.topic), {"score": .5})["score"]
        if q.id not in seen:
            return (1, level, q.difficulty, q.id)
        at, run = seen[q.id]
        overdue = (now - at) - timedelta(days=GAPS[min(run, 3)])
        return (0, level, q.difficulty, q.id) if overdue >= timedelta(0) else (2, -overdue.total_seconds(), 0, q.id)

    return sorted(pool, key=rank)[:count]
