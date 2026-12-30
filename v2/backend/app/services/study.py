"""Helpers for the student routes: question and script output, written-answer settling, tutor replies."""
from __future__ import annotations

import hashlib
import re

from sqlalchemy.orm import Session

from app.models import Attempt, Cached, Chat, Question, Script, Student
from app.schemas.study import AskIn
from app.services import gemini, learning

def public_question(q: Question, with_answer: bool) -> dict:
    hide = () if with_answer else ("why", "trap", "model")
    out = {"id": q.id, "subject": q.subject, "topic": q.topic, "kind": q.kind, "difficulty": q.difficulty, "marks": q.marks,
           "en": {k: v for k, v in q.en.items() if k not in hide}, "bn": {k: v for k, v in q.bn.items() if k not in hide}}
    if with_answer:
        out |= {"answer": q.answer, "rubric": [{k: p[k] for k in ("id", "marks", "en", "bn")} for p in q.rubric] if q.rubric else None}
    return out


def script_out(db: Session, x: Script) -> dict:
    by_id = {p["id"]: p for p in x.question.rubric}
    return {"id": x.id, "question": public_question(x.question, x.status != "review" or bool(x.points)), "text": x.text, "has_photo": bool(x.photo), "status": x.status, "marks": x.marks,
            "confidence": x.confidence, "engine": x.engine, "comment": x.comment, "created_at": x.created_at,
            "points": [{**p, "en": by_id[p["id"]]["en"], "bn": by_id[p["id"]]["bn"]} for p in x.points if p["id"] in by_id]}


def settle(db: Session, x: Script) -> None:
    """Counts the result towards progress once it is trusted, and again if a teacher changes it."""
    a, score = db.get(Attempt, x.id), x.marks / x.question.marks
    if a:
        a.score = score
    else:
        db.add(Attempt(id=x.id, user_id=x.user_id, question_id=x.question_id, topic=x.question.topic, subject=x.question.subject, score=score, mode="written"))
    learning.award(db, x.user_id, f"w:{x.question_id}", 10 + 10 * x.marks)


DISTRESS = re.compile(r"kill myself|suicid|end my life|want to die|hurt myself|self.?harm|আত্মহত্যা|মরে যেতে|মরতে চাই|নিজেকে শেষ|more jete chai|morte chai", re.I)
CARE = {"en": "I'm really glad you told me. What you're feeling matters much more than any exam. Please talk to someone you trust right now: a parent, a relative, a teacher or a friend. If you might be in danger, call 999. Are you safe at this moment, and is someone near you?",
         "bn": "আমাকে বলেছ, ভালো করেছ। তোমার কষ্টটা যেকোনো পরীক্ষার চেয়ে অনেক বেশি জরুরি। এখনই বিশ্বাস করো এমন কারও সঙ্গে কথা বলো: মা-বাবা, আত্মীয়, শিক্ষক বা বন্ধু। বিপদ মনে হলে ৯৯৯-এ ফোন করো। এই মুহূর্তে তুমি কি নিরাপদ? কাছে কেউ আছে?"}


def chat(c: Chat) -> dict:
    return {"id": c.id, "role": c.role, "text": c.text, "sources": c.sources, "at": c.at}


def reply(db: Session, s: Student, body: AskIn, notes: list[dict], history: list[dict]) -> str:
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
