"""Teacher desk: marking queue, question bank, flags, and how well the machine agrees with teachers."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.content.questions import T
from app.core import audit
from app.core.accounts import User
from app.core.database import get_db
from app.core.security import roles
from app.models import Flag, Question, Script, Student, Usage
from app.routers.study import LEVELS, script_out, settle
from app.services import learning, marking

router = APIRouter(prefix="/teach", tags=["Teachers"])
STAFF = ("teacher", "admin")


@router.get("/queue")
def queue(_: User = Depends(roles(*STAFF)), db: Session = Depends(get_db)):
    rows = db.scalars(select(Script).where(Script.status == "review").order_by(Script.created_at).limit(50)).all()
    out = []
    for x in rows:
        full = script_out(db, x)
        full["question"] |= {"en": x.question.en, "bn": x.question.bn, "rubric": [{k: p[k] for k in ("id", "marks", "en", "bn")} for p in x.question.rubric]}
        out.append({**full, "level": db.get(Student, x.user_id).level})  # no name: fairer marking
    return out


class DecisionIn(BaseModel):
    got: list[str]
    comment: str = Field("", max_length=1000)


@router.post("/scripts/{script_id}")
def finalise(script_id: str, body: DecisionIn, user: User = Depends(roles(*STAFF)), db: Session = Depends(get_db)):
    x = db.get(Script, script_id)
    if not x:
        raise HTTPException(404, "Answer not found.")
    rubric = x.question.rubric
    if any(i not in {p["id"] for p in rubric} for i in body.got):
        raise HTTPException(422, "Unknown mark.")
    old = {p["id"]: p for p in x.points}
    x.points = [{"id": p["id"], "marks": p["marks"], "got": p["id"] in body.got, "evidence": old.get(p["id"], {}).get("evidence", ""), "hint": None, "partial": False} for p in rubric]
    x.marks, x.status, x.comment = sum(p["marks"] for p in x.points if p["got"]), "final", body.comment
    settle(db, x)
    audit.record(db, user, "script.marked", "script", x.id, {"marks": x.marks, "machine": x.machine_marks})
    db.commit()
    return script_out(db, x)


@router.get("/stats")
def stats(_: User = Depends(roles(*STAFF)), db: Session = Depends(get_db)):
    pairs = [(x.machine_marks, x.marks) for x in db.scalars(select(Script).where(Script.status == "final", Script.machine_marks.is_not(None)))]
    cost, n = db.execute(select(func.coalesce(func.sum(Usage.cost_paisa), 0), func.coalesce(func.sum(Usage.count), 0)).where(Usage.day == learning.today())).one()
    paying = [s for s in db.scalars(select(Student).where(Student.plan != "free")) if learning.plan_of(s) != "free"]
    return {"students": db.scalar(select(func.count()).select_from(Student)), "paying": len(paying), "monthly_bdt": sum(learning.PLANS[s.plan]["price"] for s in paying),
            "agree_pct": round(100 * sum(abs(a - b) <= 1 for a, b in pairs) / len(pairs)) if pairs else None, "compared": len(pairs),
            "waiting": db.scalar(select(func.count()).select_from(Script).where(Script.status == "review")), "flags": db.scalar(select(func.count()).select_from(Flag).where(Flag.open)),
            "ai_cost_today_bdt": cost / 100, "ai_calls_today": n, "questions": db.scalar(select(func.count()).select_from(Question).where(Question.status == "live"))}


@router.get("/questions")
def questions(_: User = Depends(roles(*STAFF)), db: Session = Depends(get_db)):
    return [{c: getattr(q, c) for c in ("id", "levels", "subject", "topic", "kind", "difficulty", "en", "bn", "answer", "rubric", "marks", "status", "author")}
            for q in db.scalars(select(Question).order_by(Question.status, Question.subject, Question.topic, Question.id))]


class Side(BaseModel):
    stem: str = Field(min_length=8, max_length=2000)
    options: list[str] | None = None
    why: str = Field("", max_length=2000)
    trap: str = Field("", max_length=1000)


class QuestionIn(BaseModel):
    levels: list[str] = Field(min_length=1)
    topic: str
    difficulty: int = Field(ge=1, le=3)
    answer: int = Field(ge=0, le=3)
    en: Side
    bn: Side

    @model_validator(mode="after")
    def _check(self):
        if self.topic not in T or any(x not in LEVELS for x in self.levels):
            raise ValueError("choose the topic and levels from the list")
        for side in (self.en, self.bn):
            o = [x.strip() for x in side.options or []]
            if len(o) != 4 or not all(o) or len(set(o)) != 4:
                raise ValueError("write four different options in both languages")
        return self


@router.post("/questions", status_code=201)
def add_question(body: QuestionIn, user: User = Depends(roles(*STAFF)), db: Session = Depends(get_db)):
    q = Question(levels=body.levels, subject=T[body.topic][0], topic=body.topic, kind="mcq", difficulty=body.difficulty, answer=body.answer, en=body.en.model_dump(), bn=body.bn.model_dump(), author=user.id)
    db.add(q)
    db.flush()
    audit.record(db, user, "question.added", "question", q.id, {"topic": q.topic})
    db.commit()
    return {"id": q.id, "status": q.status}


@router.post("/questions/{question_id}/status")
def set_status(question_id: str, to: Literal["live", "pulled"], user: User = Depends(roles(*STAFF)), db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(404, "Question not found.")
    if to == "live" and q.author == user.id:
        raise HTTPException(403, "A second teacher must check a question before students see it.")
    q.status = to
    audit.record(db, user, f"question.{to}", "question", q.id)
    db.commit()
    return {"id": q.id, "status": q.status}


@router.get("/flags")
def flags(_: User = Depends(roles(*STAFF)), db: Session = Depends(get_db)):
    return [{"id": f.id, "note": f.note, "at": f.at, "question": {"id": f.question.id, "en": f.question.en, "answer": f.question.answer, "status": f.question.status}} for f in db.scalars(select(Flag).where(Flag.open).order_by(Flag.at))]


@router.post("/flags/{flag_id}/close")
def close_flag(flag_id: str, _: User = Depends(roles(*STAFF)), db: Session = Depends(get_db)):
    f = db.get(Flag, flag_id)
    if f:
        f.open = False
        db.commit()
    return {"ok": True}


class TryIn(BaseModel):
    text: str = Field(max_length=6000)


@router.post("/questions/{question_id}/try-marking")
def try_marking(question_id: str, body: TryIn, _: User = Depends(roles(*STAFF)), db: Session = Depends(get_db)):
    """Lets a teacher test the rubric on a sample answer before trusting it."""
    q = db.get(Question, question_id)
    if not q or not q.rubric:
        raise HTTPException(404, "No rubric for this question.")
    points, conf = marking.mark(q.rubric, body.text)
    return {"points": points, "marks": sum(p["marks"] for p in points if p["got"]), "of": q.marks, "confidence": conf, "to_teacher": conf < marking.REVIEW_BELOW}
