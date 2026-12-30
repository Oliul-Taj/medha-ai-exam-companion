"""Student side: onboarding, practice, exams, written answers, tutor, labs, progress, plans.

Request bodies live in app/schemas/study.py; shared helpers live in app/services/study.py."""
from __future__ import annotations

import random

import secrets
from collections import defaultdict
from datetime import timedelta

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.content.questions import T
from app.core import audit, security
from app.core.accounts import Tenant, User
from app.core.config import get_settings
from app.core.crypto import sign_token, verify_token
from app.core.database import get_db, utcnow
from app.core.files import path_of, save_image
from app.core.security import roles
from app.models import Attempt, Chat, Exam, Flag, Question, Script, Student, Xp
from app.schemas.study import (LEVELS, SUBJECTS, Answer, AnswersIn, AskIn, ExamIn, FlagIn, ResultIn, SettingsIn,  # noqa: F401
                               SignupIn, SubmitIn)
from app.services import gemini, labs, learning, marking
from app.services.study import CARE as _CARE
from app.services.study import DISTRESS as _DISTRESS
from app.services.study import chat as _chat
from app.services.study import public_question as _public
from app.services.study import reply as _reply
from app.services.study import script_out, settle  # noqa: F401  (used by routers/teach.py)
from app.services.notes import search

router = APIRouter(tags=["Study"])




@router.get("/catalogue")
def catalogue():
    return {"levels": {k: {"en": e, "bn": b} for k, (e, b) in LEVELS.items()}, "subjects": {k: {"en": e, "bn": b} for k, (e, b) in SUBJECTS.items()},
            "topics": {k: {"subject": s, "en": e, "bn": b} for k, (s, e, b) in T.items()},
            "plans": [{"id": k, **v} for k, v in learning.PLANS.items()], "sandbox": get_settings().SANDBOX, "ai": gemini.enabled()}


@router.post("/signup", status_code=201)
def signup(body: SignupIn, db: Session = Depends(get_db)):
    if body.under_18 and not (body.guardian_agrees and (body.guardian_contact or "").strip()):
        raise HTTPException(422, "A parent or guardian needs to agree first. Ask them to add their phone or email.")
    tenant = db.scalar(select(Tenant)) or Tenant(name="Medha AI")
    db.add(tenant)
    db.flush()
    u = User(tenant_id=tenant.id, email=body.email.lower(), password_hash=security.hash_password(body.password), full_name=body.full_name, role="student")
    db.add(u)
    try:
        db.flush()
    except IntegrityError:
        raise HTTPException(409, "An account with this email exists. Sign in instead.")
    db.add(Student(user_id=u.id, nickname=body.full_name.split()[0][:40], level=body.level, subjects=body.subjects, exam_date=body.exam_date, under_18=body.under_18,
                   guardian_contact=body.guardian_contact if body.under_18 else None, guardian_ok_at=utcnow() if body.under_18 else None))
    audit.record(db, u, "student.joined", "user", u.id, {"guardian_ok": body.guardian_agrees} if body.under_18 else {})
    out = security.issue_tokens(db, u)
    db.commit()
    return out


def me(user: User = Depends(roles("student")), db: Session = Depends(get_db)) -> Student:
    return db.get(Student, user.id)




# --- Home and settings -----------------------------------------------------------------------
@router.get("/home")
def home(s: Student = Depends(me), db: Session = Depends(get_db)):
    t = learning.today()
    m = learning.mastery(db, s.user_id)
    weak = sorted(((k, v) for k, v in m.items() if v["answers"] >= 2 and v["score"] < .7), key=lambda x: x[1]["score"])[:3]
    days = dict(db.execute(select(Xp.day, func.sum(Xp.amount)).where(Xp.user_id == s.user_id, Xp.day > t - timedelta(days=7)).group_by(Xp.day)).all())
    return {"nickname": s.nickname, "level": s.level, "subjects": s.subjects, "exam_date": s.exam_date, "days_left": (s.exam_date - t).days if s.exam_date and s.exam_date >= t else None,
            "streak": learning.streak(db, s.user_id), "xp": learning.xp_total(db, s.user_id), "today": days.get(t, 0), "week": [{"day": t - timedelta(days=i), "xp": days.get(t - timedelta(days=i), 0)} for i in range(6, -1, -1)],
            "weak": [{"subject": k[0], "topic": k[1], **v} for k, v in weak], "mastery": [{"subject": k[0], "topic": k[1], **v} for k, v in m.items()],
            "plan": learning.plan_of(s), "plan_until": s.plan_until, "quota": learning.quota(db, s), "on_board": s.on_board, "sharing": s.share_version > 0,
            "waiting": db.scalar(select(func.count()).select_from(Script).where(Script.user_id == s.user_id, Script.status == "review"))}




@router.put("/settings")
def settings(body: SettingsIn, s: Student = Depends(me), db: Session = Depends(get_db)):
    if body.level not in LEVELS or any(x not in SUBJECTS for x in body.subjects):
        raise HTTPException(422, "Choose from the list.")
    for k, v in body.model_dump().items():
        setattr(s, k, v)
    db.commit()
    return home(s, db)


# --- Practice (works offline: the pack carries answers, results come back in a batch) ---------
@router.get("/practice")
def practice(subject: str, topic: str = "", count: int = 10, s: Student = Depends(me), db: Session = Depends(get_db)):
    return [_public(q, True) for q in learning.pick(db, s, subject, topic, max(1, min(count, 20)))]






@router.post("/practice/answers")
def answers(body: AnswersIn, s: Student = Depends(me), db: Session = Depends(get_db)):
    xp, t = 0, learning.today()
    for a in body.answers:
        if db.get(Attempt, a.id):
            continue
        q = db.get(Question, a.question_id)
        if not q or q.kind != "mcq":
            continue
        right = q.answer == a.chosen
        db.add(Attempt(id=a.id, user_id=s.user_id, question_id=q.id, topic=q.topic, subject=q.subject, score=float(right), chosen=a.chosen, mode="practice"))
        db.flush()
        xp += learning.award(db, s.user_id, f"q:{q.id}:{t}", 10 if right else 3)  # trying counts; repeating the same one today does not
    db.commit()
    return {"xp": xp, "streak": learning.streak(db, s.user_id)}


# --- Timed exam ------------------------------------------------------------------------------


@router.post("/exams", status_code=201)
def start_exam(body: ExamIn, s: Student = Depends(me), db: Session = Depends(get_db)):
    pool = [q for q in db.scalars(select(Question).where(Question.status == "live", Question.kind == "mcq", Question.subject == body.subject)) if s.level in q.levels]
    if len(pool) < 4:
        raise HTTPException(409, "Not enough questions in this subject yet.")
    chosen = random.SystemRandom().sample(pool, min(body.count, len(pool)))
    e = Exam(user_id=s.user_id, subject=body.subject, questions=[q.id for q in chosen], ends_at=utcnow() + timedelta(seconds=75 * len(chosen)))
    db.add(e)
    db.commit()
    return {"id": e.id, "ends_at": e.ends_at, "seconds": 75 * len(chosen), "questions": [_public(q, False) for q in chosen]}




@router.post("/exams/{exam_id}/submit")
def submit_exam(exam_id: str, body: SubmitIn, s: Student = Depends(me), db: Session = Depends(get_db)):
    e = db.get(Exam, exam_id)
    if not e or e.user_id != s.user_id:
        raise HTTPException(404, "Exam not found.")
    late = utcnow() > e.ends_at + timedelta(seconds=20)
    given = {} if late else {k: v for k, v in body.answers.items() if k in e.questions}
    if db.execute(update(Exam).where(Exam.id == e.id, Exam.submitted_at.is_(None)).values(submitted_at=utcnow(), answers=given)).rowcount:
        score = 0
        for qid in e.questions:
            q = db.get(Question, qid)
            right = given.get(qid) == q.answer
            score += right
            if qid in given:
                db.add(Attempt(id=f"{e.id[:20]}{qid}"[:40], user_id=s.user_id, question_id=qid, topic=q.topic, subject=q.subject, score=float(right), chosen=given[qid], mode="exam"))
        db.execute(update(Exam).where(Exam.id == e.id).values(score=score))
        learning.award(db, s.user_id, f"exam:{e.id}", score * 12)
        db.commit()
    db.refresh(e)
    return {"score": e.score, "total": len(e.questions), "late": late, "answers": e.answers, "questions": [_public(db.get(Question, q), True) for q in e.questions]}


# --- Written answers -------------------------------------------------------------------------


@router.get("/written")
def written(s: Student = Depends(me), db: Session = Depends(get_db)):
    qs = [q for q in db.scalars(select(Question).where(Question.status == "live", Question.kind == "written")) if s.level in q.levels and q.subject in s.subjects]
    mine = db.scalars(select(Script).where(Script.user_id == s.user_id).order_by(Script.created_at.desc()).limit(30))
    return {"questions": [_public(q, False) for q in qs], "scripts": [script_out(db, x) for x in mine]}


@router.post("/written/{question_id}", status_code=201)
def submit_written(question_id: str, text: str = Form("", max_length=6000), photo: UploadFile | None = File(None), s: Student = Depends(me), db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q or q.kind != "written" or q.status != "live":
        raise HTTPException(404, "Question not found.")
    if not text.strip() and not photo:
        raise HTTPException(422, "Write your answer or add a photo of it.")
    name = save_image(photo) if photo else None
    learning.spend(db, s, "mark")
    db.commit()  # quota is held before the slow part; no lock is kept while waiting for a model
    x, result = Script(user_id=s.user_id, question=q, text=text, photo=name, status="review"), None
    if photo and gemini.enabled():
        result = gemini.mark_photo(q.en["stem"], q.rubric, path_of(name))
        if result:
            x.text, x.points, x.confidence, cost = result
            x.engine = "gemini"
            learning.add_cost(db, s, "mark", cost)
    elif text.strip() and not photo:
        x.points, x.confidence = marking.mark(q.rubric, text)
        x.engine, result = "rubric", True
    if result:
        x.marks = x.machine_marks = sum(p["marks"] for p in x.points if p["got"])
        x.status = "marked" if x.confidence >= marking.REVIEW_BELOW else "review"
    db.add(x)
    db.flush()
    if x.status == "marked":
        settle(db, x)
    db.commit()
    return script_out(db, x)




@router.post("/scripts/{script_id}/ask-teacher")
def ask_teacher(script_id: str, s: Student = Depends(me), db: Session = Depends(get_db)):
    x = db.get(Script, script_id)
    if not x or x.user_id != s.user_id:
        raise HTTPException(404, "Answer not found.")
    if x.status == "marked":
        x.status = "review"
        db.commit()
    return script_out(db, x)


@router.get("/scripts/{script_id}/photo")
def script_photo(script_id: str, user: User = Depends(roles("student", "teacher", "admin")), db: Session = Depends(get_db)):
    x = db.get(Script, script_id)
    if not x or (user.role == "student" and x.user_id != user.id):
        raise HTTPException(404, "Not found")
    return FileResponse(path_of(x.photo or ""), media_type="image/jpeg")


# --- Tutor -----------------------------------------------------------------------------------






@router.get("/tutor")
def tutor_history(s: Student = Depends(me), db: Session = Depends(get_db)):
    rows = db.scalars(select(Chat).where(Chat.user_id == s.user_id).order_by(Chat.id.desc()).limit(40)).all()
    return {"messages": [_chat(c) for c in reversed(rows)], "quota": learning.quota(db, s)["tutor"]}


@router.delete("/tutor", status_code=204)
def clear_tutor(s: Student = Depends(me), db: Session = Depends(get_db)):
    for c in db.scalars(select(Chat).where(Chat.user_id == s.user_id)):
        db.delete(c)
    db.commit()


@router.post("/tutor")
def ask(body: AskIn, s: Student = Depends(me), db: Session = Depends(get_db)):
    sources: list = []
    if _DISTRESS.search(body.text):  # answered at once: no quota, no model, nothing about homework
        reply = _CARE[body.lang]
    else:
        learning.spend(db, s, "tutor")
        db.commit()
        notes = search(body.text)
        history = [{"role": c.role, "text": c.text} for c in reversed(db.scalars(select(Chat).where(Chat.user_id == s.user_id).order_by(Chat.id.desc()).limit(6)).all())]
        if not notes and history:  # "why?" on its own: look at what came before
            notes = search(" ".join(h["text"] for h in history[-2:]) + " " + body.text)
        sources = [{"id": n["id"], "en": n["topic_en"], "bn": n["topic_bn"]} for n in notes]
        reply = _reply(db, s, body, notes, history)
    q, a = Chat(user_id=s.user_id, role="student", text=body.text), Chat(user_id=s.user_id, role="tutor", text=reply, sources=sources)
    db.add(q)
    db.flush()
    db.add(a)
    db.commit()
    return {"messages": [_chat(q), _chat(a)], "quota": learning.quota(db, s)["tutor"]}




# --- Virtual labs ----------------------------------------------------------------------------
@router.get("/labs/{lab}")
def lab_setup(lab: str, s: Student = Depends(me)):
    return labs.setup(lab, s.user_id, learning.today())




@router.post("/labs/{lab}/result")
def lab_result(lab: str, body: ResultIn, s: Student = Depends(me), db: Session = Depends(get_db)):
    r = labs.check(lab, s.user_id, learning.today(), body.value)
    r["xp"] = learning.award(db, s.user_id, f"lab:{lab}:{learning.today()}", 30) if r["ok"] else 0
    db.commit()
    return r


# --- Leaderboard, sharing, flags, plans ------------------------------------------------------
@router.get("/board")
def board(s: Student = Depends(me), db: Session = Depends(get_db)):
    """This week, only students who chose to appear, nicknames only."""
    t = learning.today()
    week = t - timedelta(days=(t.weekday() - 5) % 7)
    total = func.sum(Xp.amount)
    rows = db.execute(select(Student.user_id, Student.nickname, total).join(Xp, Xp.user_id == Student.user_id).where(Student.on_board, Student.level == s.level, Xp.day >= week)
                      .group_by(Student.user_id, Student.nickname).order_by(total.desc()).limit(20)).all()
    return {"since": week, "joined": s.on_board, "mine": learning.xp_total(db, s.user_id, week), "rows": [{"rank": i + 1, "name": n, "xp": x, "me": uid == s.user_id} for i, (uid, n, x) in enumerate(rows)]}


@router.post("/share")
def share(on: bool, s: Student = Depends(me), db: Session = Depends(get_db)):
    s.share_version = secrets.randbelow(2**30) + 1 if on else 0  # turning it off or on again kills old links
    db.commit()
    return {"token": sign_token("PRG", {"u": s.user_id, "v": s.share_version}) if on else None}


@router.get("/progress/{token}")
def progress(token: str, db: Session = Depends(get_db)):
    """What a parent sees. No answers, no tutor messages, no contact details."""
    body = verify_token("PRG", token)
    s = db.get(Student, body["u"]) if body else None
    if not s or not s.share_version or s.share_version != body["v"]:
        raise HTTPException(404, "This link is no longer active.")
    since = learning.today() - timedelta(days=7)
    by = defaultdict(list)
    for a in db.scalars(select(Attempt).where(Attempt.user_id == s.user_id, Attempt.at > utcnow() - timedelta(days=7))):
        by[a.subject].append(a.score)
    return {"name": s.nickname, "level": s.level, "exam_date": s.exam_date, "streak": learning.streak(db, s.user_id), "xp_week": learning.xp_total(db, s.user_id, since),
            "days_active": db.scalar(select(func.count(Xp.day.distinct())).where(Xp.user_id == s.user_id, Xp.day > since)), "subjects": [{"subject": k, "answers": len(v), "score": round(sum(v) / len(v), 2)} for k, v in sorted(by.items())]}




@router.post("/questions/{question_id}/flag", status_code=201)
def flag(question_id: str, body: FlagIn, s: Student = Depends(me), db: Session = Depends(get_db)):
    if not db.get(Question, question_id):
        raise HTTPException(404, "Question not found.")
    db.add(Flag(question_id=question_id, user_id=s.user_id, note=body.note))
    db.commit()
    return {"ok": True}


@router.post("/plans/{plan}/sandbox-pay")
def sandbox_pay(plan: str, s: Student = Depends(me), db: Session = Depends(get_db)):
    """Stands in for a bKash / Nagad / SSLCommerz callback. Off outside the demo."""
    p = learning.PLANS.get(plan)
    if not get_settings().SANDBOX or not p or not p["price"]:
        raise HTTPException(404, "Not found")
    start = s.plan_until if learning.plan_of(s) == plan else utcnow()
    s.plan, s.plan_until = plan, start + timedelta(days=p["days"])
    audit.record(db, db.get(User, s.user_id), "plan.started", "plan", plan, {"until": s.plan_until})
    db.commit()
    return home(s, db)
