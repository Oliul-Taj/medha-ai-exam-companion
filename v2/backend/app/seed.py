from __future__ import annotations

import random
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.questions import MCQ, WRITTEN
from app.core.accounts import Tenant, User
from app.core.bootstrap import demo_users, ensure_admin
from app.core.config import get_settings
from app.core.database import utcnow
from app.models import Attempt, Question, Script, Student, Xp
from app.services import learning, marking

SANDBOX_PASSWORD = "MedhaV2!2026"
SANDBOX_ACCOUNTS = [
    {"email": "student@medha.demo", "label_en": "Student, O Level", "label_bn": "শিক্ষার্থী, ও লেভেল"},
    {"email": "hsc@medha.demo", "label_en": "Student, HSC", "label_bn": "শিক্ষার্থী, এইচএসসি"},
    {"email": "teacher@medha.demo", "label_en": "Teacher", "label_bn": "শিক্ষক"},
    {"email": "admin@medha.demo", "label_en": "Administrator", "label_bn": "প্রশাসক"},
]
_PEOPLE = {"student@medha.demo": {"full_name": "Arif Rahman", "role": "student"}, "hsc@medha.demo": {"full_name": "Tasnim Akter", "role": "student", "lang": "bn"},
           "teacher@medha.demo": {"full_name": "Farida Yasmin", "role": "teacher"}, "admin@medha.demo": {"full_name": "Medha Admin", "role": "admin"}}


def seed(db: Session) -> None:
    ensure_admin(db, "admin", "Medha AI")
    known = set(db.scalars(select(Question.id)))
    db.add_all(Question(**q, status="live", author="Medha starter set") for q in [*MCQ, *WRITTEN] if q["id"] not in known)
    db.commit()
    if not get_settings().SANDBOX or db.scalar(select(User.id).limit(1)):
        return
    rng, now, today = random.Random(5), utcnow(), learning.today()
    tenant = Tenant(name="Medha AI")
    db.add(tenant)
    db.flush()
    u = demo_users(db, tenant.id, SANDBOX_ACCOUNTS, SANDBOX_PASSWORD, _PEOPLE)
    a, h = u["student@medha.demo"], u["hsc@medha.demo"]
    db.add_all([Student(user_id=a.id, nickname="Arif", level="olevel", subjects=["chemistry", "maths", "physics"], exam_date=today + timedelta(days=128), under_18=False, on_board=True),
                Student(user_id=h.id, nickname="Tasnim", level="hsc", subjects=["chemistry", "physics"], exam_date=today + timedelta(days=96), under_18=False, on_board=False)])
    good = {"motion": .9, "forces": .8, "energy": .75, "electricity": .3, "waves": .6, "mole": .35, "acids": .55, "algebra": .85, "calculus": .5}
    for back in range(6, 0, -1):
        for q in rng.sample([x for x in MCQ if x["topic"] in good and "olevel" in x["levels"]], 5):
            right = rng.random() < good[q["topic"]]
            db.add(Attempt(id=f"seed-{back}-{q['id']}", user_id=a.id, question_id=q["id"], topic=q["topic"], subject=q["subject"], score=float(right), chosen=q["answer"] if right else (q["answer"] + 1) % 4, mode="practice", at=now - timedelta(days=back)))
            db.add(Xp(user_id=a.id, key=f"q:{q['id']}:{today - timedelta(days=back)}", amount=10 if right else 3, day=today - timedelta(days=back)))
    for i, (name, xp) in enumerate([("Rafi", 210), ("Mithila", 185), ("Sadman", 96), ("Nabila", 60)]):
        o = User(tenant_id=tenant.id, email=f"classmate{i}@medha.demo", password_hash=a.password_hash, full_name=name, role="student")
        db.add(o)
        db.flush()
        db.add_all([Student(user_id=o.id, nickname=name, level="olevel", subjects=["physics"], under_18=False, on_board=True), Xp(user_id=o.id, key="seed", amount=xp, day=today)])
    written = {q["id"]: q for q in WRITTEN}
    for sid, qid, text, status in [("seed-script-1", "wr-e1", "PE = mgh = 10 x 9.8 x 50 = 4900 J. When it falls the energy changes so at half way 25 m they are equal.", "marked"),
                                   ("seed-script-2", "wr-f1", "She goes down because of gravity and speeds up. The wind pushes harder on her the quicker she goes until both pushes match, and after that her speed does not change any more.", "review")]:
        points, conf = marking.mark(written[qid]["rubric"], text)
        got = sum(p["marks"] for p in points if p["got"])
        db.add(Script(id=sid, user_id=a.id, question_id=qid, text=text, points=points, marks=got, machine_marks=got, confidence=conf, engine="rubric", status=status, created_at=now - timedelta(hours=20)))
    db.commit()
