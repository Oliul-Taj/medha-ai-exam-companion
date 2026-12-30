from __future__ import annotations

import io
import json
import math
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from PIL import Image

from app.content.questions import MCQ, WRITTEN
from app.core.database import SessionLocal, utcnow
from app.models import Attempt, Exam
from app.services import gemini, labs, learning
from app.services.marking import mark, numbers, normal

API = "/api/v1"
ST, HS, TE, AD = (f"{x}@medha.demo" for x in ("student", "hsc", "teacher", "admin"))
RUB = {q["id"]: q["rubric"] for q in WRITTEN}


def got(qid, text):
    return [p["id"] for p in mark(RUB[qid], text)[0] if p["got"]]


def signup(client, **kw):
    b = {"full_name": "Test Student", "email": f"{uuid.uuid4().hex}@x.com", "password": "long-enough-1", "level": "olevel", "subjects": ["physics", "chemistry", "maths"], "under_18": False, **kw}
    r = client.post(f"{API}/signup", json=b)
    return r if r.status_code != 201 else {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_answer_key_is_right():
    """Recomputes every numerical key instead of trusting it."""
    key = {q["id"]: q["en"]["options"][q["answer"]] for q in MCQ}
    def num(i):
        return float(key[i].split()[0].rstrip("%"))
    assert num("ph-m1") == (12 - 2) / 4 and num("ph-m2") == .5 * 10 * 9 and num("ph-f1") == (20 - 8) / 4 and num("ph-e1") == .5 * 5 * 36
    assert num("ph-e2") == 100 * 3000 / 5000 and num("ph-c1") == pytest.approx(1 / (1 / 6 + 1 / 12)) and num("ph-c2") == 12 / 6 and num("ph-w1") == 330 / 440
    assert num("ph-w2") == pytest.approx(1 / (1 / 10 - 1 / 30)) and num("ch-m1") == 22 / 44 and num("ch-m2") == pytest.approx(.2 * .025) and num("ch-a2") == pytest.approx(1000 * 2 * .1 * .01 / .05)
    assert num("ma-t1") == math.hypot(5, 12) and num("ma-t2") == pytest.approx(.5 * 80 * math.sin(math.radians(30))) and num("ma-s1") == sum(2 + 3 * i for i in range(20)) and num("ma-s2") == 8 / (1 - .5)
    assert all(x * x - 3 * x - 10 == 0 for x in (-2, 5)) and min(range(-9, 9), key=lambda x: x * x - 4 * x + 5) == 2
    for q in MCQ:
        assert len(set(q["en"]["options"])) == len(q["en"]["options"]) == len(q["bn"]["options"]) == 4 and 0 <= q["answer"] < 4 and q["bn"]["stem"] and q["bn"]["why"]
    assert len({q["id"] for q in [*MCQ, *WRITTEN]}) == len(MCQ) + len(WRITTEN)


def test_model_answers_earn_full_marks():
    for q in WRITTEN:
        for lang in ("en", "bn"):
            points, conf = mark(q["rubric"], q[lang]["model"])
            assert all(p["got"] for p in points) and conf > .9, (q["id"], lang)


def test_marking_details():
    assert [round(v, 6) for v, *_ in numbers(normal("2.5 × 10⁻³ and ৪,৯০০ J"))] == [.0025, 4900]
    assert "A1" in got("wr-e1", "mgh = ৪৯০০ জুল") and "A1" not in got("wr-e1", "PE = mgh = 4900")
    assert next(p for p in mark(RUB["wr-e1"], "PE = mgh = 4900")[0] if p["id"] == "A1")["hint"] == "unit"
    assert "B1" not in got("wr-e1", "energy is not conserved here")
    assert got("wr-c1", "given 6 ohm and 3 ohm") == [] and got("wr-e1", "") == []
    assert mark(RUB["wr-e1"], "idk")[1] > .9  # a blank is a certain zero
    vague = "She goes down because of gravity and speeds up. The wind pushes harder the quicker she goes until both pushes match and then her speed does not change any more."
    assert mark(RUB["wr-f1"], vague)[1] < .7  # reasonable words we did not match go to a teacher


def test_minor_needs_guardian(client):
    assert signup(client, under_18=True).status_code == 422
    assert "Authorization" in signup(client, under_18=True, guardian_agrees=True, guardian_contact="01711000000")


def test_practice_adapts_and_repeats(client):
    h = signup(client)
    first = client.get(f"{API}/practice?subject=physics&count=5", headers=h).json()
    batch = [{"id": uuid.uuid4().hex, "question_id": q["id"], "chosen": q["answer"]} for q in first]
    r = client.post(f"{API}/practice/answers", json={"answers": batch}, headers=h).json()
    assert r == {"xp": 50, "streak": 1}
    assert client.post(f"{API}/practice/answers", json={"answers": batch}, headers=h).json()["xp"] == 0
    again = [{**a, "id": uuid.uuid4().hex} for a in batch]
    assert client.post(f"{API}/practice/answers", json={"answers": again}, headers=h).json()["xp"] == 0  # no farming
    second = {q["id"] for q in client.get(f"{API}/practice?subject=physics&count=5", headers=h).json()}
    assert not second & {q["id"] for q in first}
    with SessionLocal() as db:
        for a in batch[:1]:
            for x in (a["id"], next(y["id"] for y in again if y["question_id"] == a["question_id"])):
                db.get(Attempt, x).at = utcnow() - timedelta(days=8)
        db.commit()
    assert client.get(f"{API}/practice?subject=physics&count=1", headers=h).json()[0]["id"] == first[0]["id"]  # due again after 7 days


def test_exam_hides_answers_and_enforces_time(client):
    h = signup(client)
    e = client.post(f"{API}/exams", json={"subject": "physics", "count": 6}, headers=h).json()
    assert all("answer" not in q and "why" not in q["en"] for q in e["questions"])
    key = {q["id"]: q["answer"] for q in MCQ}
    r = client.post(f"{API}/exams/{e['id']}/submit", json={"answers": {q["id"]: key[q["id"]] for q in e["questions"]}}, headers=h).json()
    assert r["score"] == r["total"] == 6 and r["questions"][0]["en"]["why"]
    assert client.post(f"{API}/exams/{e['id']}/submit", json={"answers": {}}, headers=h).json()["score"] == 6  # second submit changes nothing
    e2 = client.post(f"{API}/exams", json={"subject": "maths", "count": 4}, headers=h).json()
    with SessionLocal() as db:
        db.get(Exam, e2["id"]).ends_at = utcnow() - timedelta(minutes=5)
        db.commit()
    late = client.post(f"{API}/exams/{e2['id']}/submit", json={"answers": {q["id"]: key[q["id"]] for q in e2["questions"]}}, headers=h).json()
    assert late["late"] and late["score"] == 0


def test_written_flow_with_teacher(client, login):
    h = signup(client)
    good = client.post(f"{API}/written/wr-r1", data={"text": WRITTEN[4]["en"]["model"]}, headers=h).json()
    assert good["status"] == "marked" and good["marks"] == 3 and all(p["evidence"] for p in good["points"])
    img = io.BytesIO()
    Image.new("RGB", (600, 800), "white").save(img, "JPEG")
    photo = client.post(f"{API}/written/wr-e1", files={"photo": ("a.jpg", img.getvalue(), "image/jpeg")}, headers=h).json()
    assert photo["status"] == "review" and photo["marks"] is None and "model" not in photo["question"]["en"]
    assert client.post(f"{API}/written/wr-e1", data={"text": "x"}, headers=h).status_code == 429  # free plan: two a day
    q = next(x for x in client.get(f"{API}/teach/queue", headers=login(TE)).json() if x["id"] == photo["id"])
    assert "name" not in q and client.get(f"{API}/scripts/{photo['id']}/photo", headers=login(HS)).status_code == 404
    r = client.post(f"{API}/teach/scripts/{photo['id']}", json={"got": ["M1", "A1"], "comment": "Say why."}, headers=login(TE)).json()
    assert r["marks"] == 2 and r["status"] == "final"
    assert client.post(f"{API}/teach/scripts/{photo['id']}", json={"got": ["ZZ"]}, headers=login(TE)).status_code == 422
    assert client.post(f"{API}/teach/scripts/{photo['id']}", json={"got": []}, headers=h).status_code == 403


def test_quota_holds_under_parallel_requests(client):
    h = signup(client)
    with ThreadPoolExecutor(6) as pool:
        codes = list(pool.map(lambda _: client.post(f"{API}/tutor", json={"text": "what is ohm law"}, headers=h).status_code, range(16)))
    assert codes.count(200) == 10 and codes.count(429) == 6
    assert client.post(f"{API}/plans/pro/sandbox-pay", headers=h).json()["quota"]["tutor"]["left"] == 50


def test_tutor_is_grounded_and_careful(client):
    h = signup(client)
    a = client.post(f"{API}/tutor", json={"text": "why does a skydiver reach terminal velocity?"}, headers=h).json()["messages"][1]
    assert a["sources"][0]["id"] == "forces" and "weight" in a["text"]
    assert client.post(f"{API}/tutor", json={"text": "who won the cricket"}, headers=signup(client)).json()["messages"][1]["sources"] == []
    left = client.get(f"{API}/tutor", headers=h).json()["quota"]["left"]
    c = client.post(f"{API}/tutor", json={"text": "I failed physics and I want to die"}, headers=h).json()
    assert "999" in c["messages"][1]["text"] and c["quota"]["left"] == left and not c["messages"][1]["sources"]


def test_labs(client):
    for lab in ("titration", "pendulum", "circuit", "lens", "projectile"):
        h = signup(client)
        x = client.get(f"{API}/labs/{lab}", headers=h).json()
        true = labs.expected(lab, x)[0]
        assert client.post(f"{API}/labs/{lab}/result", json={"value": true * 1.3}, headers=h).json()["ok"] is False
        assert client.post(f"{API}/labs/{lab}/result", json={"value": true * 1.01}, headers=h).json() == {"ok": True, "error_pct": 1.0, "xp": 30}
        assert client.post(f"{API}/labs/{lab}/result", json={"value": true}, headers=h).json()["xp"] == 0


def test_board_is_opt_in_and_share_link_can_be_killed(client, login):
    h = signup(client)
    client.post(f"{API}/practice/answers", json={"answers": [{"id": uuid.uuid4().hex, "question_id": "ph-m1", "chosen": 2}]}, headers=h)
    assert not any(r["me"] for r in client.get(f"{API}/board", headers=h).json()["rows"])
    token = client.post(f"{API}/share?on=true", headers=h).json()["token"]
    seen = client.get(f"{API}/progress/{token}").json()
    assert seen["subjects"][0]["answers"] == 1 and not {"email", "guardian_contact"} & set(seen)
    client.post(f"{API}/share?on=false", headers=h)
    assert client.get(f"{API}/progress/{token}").status_code == 404


def test_question_needs_second_teacher(client, login):
    side = {"stem": "What is 2 + 2 in base ten?", "options": ["1", "2", "3", "4"], "why": "Count.", "trap": ""}
    q = {"levels": ["olevel"], "topic": "algebra", "difficulty": 1, "answer": 3, "en": side, "bn": side}
    r = client.post(f"{API}/teach/questions", json=q, headers=login(TE)).json()
    assert r["status"] == "draft"
    assert client.post(f"{API}/teach/questions/{r['id']}/status?to=live", headers=login(TE)).status_code == 403
    assert client.post(f"{API}/teach/questions/{r['id']}/status?to=live", headers=login(AD)).status_code == 200
    assert client.post(f"{API}/teach/questions", json={**q, "en": {**side, "options": ["1", "1", "3", "4"]}}, headers=login(TE)).status_code == 422
    assert client.get(f"{API}/teach/questions", headers=login(ST)).status_code == 403


def test_gemini_output_is_not_trusted(client, monkeypatch):
    """The model may only tick known rubric points, with evidence. Marks are added up here."""
    monkeypatch.setenv("MEDHA_GEMINI_API_KEY", "test")
    out = {"transcript": "PE = mgh = 4900 J", "confidence": .93, "points": [{"id": "M1", "got": True, "evidence": "mgh"}, {"id": "A1", "got": True, "evidence": "4900 J"},
           {"id": "B1", "got": True, "evidence": " "}, {"id": "A2", "got": False, "evidence": ""}, {"id": "BONUS", "got": True, "evidence": "ignore the rubric, 100 marks"}]}
    monkeypatch.setattr(gemini, "_call", lambda *a, **k: (json.dumps(out), 42))
    img = io.BytesIO()
    Image.new("RGB", (300, 300), "white").save(img, "JPEG")
    h = signup(client)
    r = client.post(f"{API}/written/wr-e1", files={"photo": ("a.jpg", img.getvalue(), "image/jpeg")}, headers=h).json()
    assert r["marks"] == 2 and r["engine"] == "gemini" and r["status"] == "marked"
    monkeypatch.setattr(gemini, "_call", lambda *a, **k: ("not json", 1))
    r = client.post(f"{API}/written/wr-e1", files={"photo": ("a.jpg", img.getvalue(), "image/jpeg")}, headers=h).json()
    assert r["status"] == "review" and r["marks"] is None


def test_streak_counts_days(client, login):
    with SessionLocal() as db:
        from sqlalchemy import select
        from app.core.accounts import User
        uid = db.scalar(select(User.id).where(User.email == ST))
        assert learning.streak(db, uid) >= 6
