"""Student side: onboarding, practice, exams, written answers, tutor, labs, progress, plans."""
from __future__ import annotations

import hashlib
import random
import re
import secrets
from collections import defaultdict
from datetime import date, timedelta

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator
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
from app.models import Attempt, Cached, Chat, Exam, Flag, Question, Script, Student, Xp
from app.services import gemini, labs, learning, marking
from app.services.notes import search

router = APIRouter(tags=["Study"])
LEVELS = {"ssc": ("SSC", "এসএসসি"), "hsc": ("HSC", "এইচএসসি"), "olevel": ("O Level", "ও লেভেল")}
SUBJECTS = {"physics": ("Physics", "পদার্থবিজ্ঞান"), "chemistry": ("Chemistry", "রসায়ন"), "maths": ("Maths", "গণিত")}


class SignupIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200)
    password: str = Field(min_length=8, max_length=200)
    level: str
    subjects: list[str] = Field(min_length=1)
    exam_date: date | None = None
    under_18: bool
    guardian_contact: str | None = Field(None, max_length=120)
    guardian_agrees: bool = False

    @field_validator("level")
    @classmethod
    def _l(cls, v):
        if v not in LEVELS:
            raise ValueError("choose a level")
        return v

    @field_validator("subjects")
    @classmethod
    def _s(cls, v):
        if any(x not in SUBJECTS for x in v):
            raise ValueError("choose from the list")
        return sorted(set(v))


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


def _public(q: Question, with_answer: bool) -> dict:
    hide = () if with_answer else ("why", "trap", "model")
    out = {"id": q.id, "subject": q.subject, "topic": q.topic, "kind": q.kind, "difficulty": q.difficulty, "marks": q.marks,
           "en": {k: v for k, v in q.en.items() if k not in hide}, "bn": {k: v for k, v in q.bn.items() if k not in hide}}
    if with_answer:
        out |= {"answer": q.answer, "rubric": [{k: p[k] for k in ("id", "marks", "en", "bn")} for p in q.rubric] if q.rubric else None}
    return out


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


class SettingsIn(BaseModel):
    nickname: str = Field(min_length=1, max_length=40)
    level: str
    subjects: list[str] = Field(min_length=1)
    exam_date: date | None = None
    on_board: bool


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


class Answer(BaseModel):
    id: str = Field(min_length=8, max_length=40)
    question_id: str
    chosen: int = Field(ge=0, le=5)


class AnswersIn(BaseModel):
    answers: list[Answer] = Field(max_length=200)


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
class ExamIn(BaseModel):
    subject: str
    count: int = Field(8, ge=4, le=20)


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


class SubmitIn(BaseModel):
    answers: dict[str, int]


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
def script_out(db: Session, x: Script) -> dict:
    by_id = {p["id"]: p for p in x.question.rubric}
    return {"id": x.id, "question": _public(x.question, x.status != "review" or bool(x.points)), "text": x.text, "has_photo": bool(x.photo), "status": x.status, "marks": x.marks,
            "confidence": x.confidence, "engine": x.engine, "comment": x.comment, "created_at": x.created_at,
            "points": [{**p, "en": by_id[p["id"]]["en"], "bn": by_id[p["id"]]["bn"]} for p in x.points if p["id"] in by_id]}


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


def settle(db: Session, x: Script) -> None:
    """Counts the result towards progress once it is trusted, and again if a teacher changes it."""
    a, score = db.get(Attempt, x.id), x.marks / x.question.marks
    if a:
        a.score = score
    else:
        db.add(Attempt(id=x.id, user_id=x.user_id, question_id=x.question_id, topic=x.question.topic, subject=x.question.subject, score=score, mode="written"))
    learning.award(db, x.user_id, f"w:{x.question_id}", 10 + 10 * x.marks)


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
_DISTRESS = re.compile(r"kill myself|suicid|end my life|want to die|hurt myself|self.?harm|আত্মহত্যা|মরে যেতে|মরতে চাই|নিজেকে শেষ|more jete chai|morte chai", re.I)
_CARE = {"en": "I'm really glad you told me. What you're feeling matters much more than any exam. Please talk to someone you trust right now: a parent, a relative, a teacher or a friend. If you might be in danger, call 999. Are you safe at this moment, and is someone near you?",
         "bn": "আমাকে বলেছ, ভালো করেছ। তোমার কষ্টটা যেকোনো পরীক্ষার চেয়ে অনেক বেশি জরুরি। এখনই বিশ্বাস করো এমন কারও সঙ্গে কথা বলো: মা-বাবা, আত্মীয়, শিক্ষক বা বন্ধু। বিপদ মনে হলে ৯৯৯-এ ফোন করো। এই মুহূর্তে তুমি কি নিরাপদ? কাছে কেউ আছে?"}


class AskIn(BaseModel):
    text: str = Field(min_length=1, max_length=800)
    lang: str = Field("en", pattern="^(en|bn)$")


def _chat(c: Chat) -> dict:
    return {"id": c.id, "role": c.role, "text": c.text, "sources": c.sources, "at": c.at}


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


def _reply(db: Session, s: Student, body: AskIn, notes: list[dict], history: list[dict]) -> str:
    if gemini.enabled():
        key = hashlib.sha256(f"{gemini.MODEL}|{s.level}|{body.lang}|{' '.join(body.text.lower().split())}".encode()).hexdigest()
        hit = db.get(Cached, key) if not history else None  # only a first question means the same for everyone
        if hit:
            hit.hits += 1
            return hit.value["text"]
        out = gemini.tutor(body.text, history, [{"topic": n["topic_en"], "text": n[body.lang]} for n in notes], s.level, "Bangla" if body.lang == "bn" else "English")
        if out:
            learning.add_cost(db, s, "tutor", out[1])
            if not history:
                db.merge(Cached(key=key, value={"text": out[0]}))
            return out[0]
    if not notes:
        return "আমার নোটে এটি নেই। পদার্থবিজ্ঞান, রসায়ন বা গণিতের একটি বিষয় নিয়ে জিজ্ঞেস করো, যেমন: “টাইট্রেশন কীভাবে করব?”" if body.lang == "bn" else "My notes do not cover that. Ask me about a physics, chemistry or maths topic, for example: “How do I do a titration calculation?”"
    n = notes[0]
    return f"{n[body.lang]}\n\n{n['ask_' + body.lang]}"


# --- Virtual labs ----------------------------------------------------------------------------
@router.get("/labs/{lab}")
def lab_setup(lab: str, s: Student = Depends(me)):
    return labs.setup(lab, s.user_id, learning.today())


class ResultIn(BaseModel):
    value: float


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


class FlagIn(BaseModel):
    note: str = Field(min_length=3, max_length=500)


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
