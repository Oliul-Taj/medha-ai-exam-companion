from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlalchemy import JSON, Boolean, Date, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.crypto import EncryptedText
from app.core.database import Base, UTCDateTime, new_id, utcnow


class Student(Base):
    __tablename__ = "students"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    nickname: Mapped[str] = mapped_column(String(40))
    level: Mapped[str] = mapped_column(String(10))  # ssc | hsc | olevel
    subjects: Mapped[list] = mapped_column(JSON)
    exam_date: Mapped[Optional[date]] = mapped_column(Date)
    under_18: Mapped[bool] = mapped_column(Boolean)
    guardian_contact: Mapped[Optional[str]] = mapped_column(EncryptedText)
    guardian_ok_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime)
    on_board: Mapped[bool] = mapped_column(Boolean, default=False)  # leaderboard is opt-in
    plan: Mapped[str] = mapped_column(String(10), default="free")
    plan_until: Mapped[Optional[datetime]] = mapped_column(UTCDateTime)
    share_version: Mapped[int] = mapped_column(Integer, default=0)  # 0 = progress link off


class Question(Base):
    __tablename__ = "questions"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    levels: Mapped[list] = mapped_column(JSON)
    subject: Mapped[str] = mapped_column(String(12), index=True)
    topic: Mapped[str] = mapped_column(String(40), index=True)
    kind: Mapped[str] = mapped_column(String(10), index=True)  # mcq | written
    difficulty: Mapped[int] = mapped_column(Integer)  # 1..3
    en: Mapped[dict] = mapped_column(JSON)  # stem, options?, why, trap, model?
    bn: Mapped[dict] = mapped_column(JSON)
    answer: Mapped[Optional[int]] = mapped_column(Integer)
    rubric: Mapped[Optional[list]] = mapped_column(JSON)
    marks: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(10), default="draft", index=True)  # draft | live | pulled
    author: Mapped[str] = mapped_column(String(160), default="")


class Attempt(Base):
    __tablename__ = "attempts"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)  # client supplied: offline-safe
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    question_id: Mapped[str] = mapped_column(ForeignKey("questions.id"), index=True)
    topic: Mapped[str] = mapped_column(String(40))
    subject: Mapped[str] = mapped_column(String(12))
    score: Mapped[float] = mapped_column(Float)  # 0..1
    chosen: Mapped[Optional[int]] = mapped_column(Integer)
    mode: Mapped[str] = mapped_column(String(10))  # practice | exam | written
    at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow, index=True)


class Exam(Base):
    __tablename__ = "exams"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    subject: Mapped[str] = mapped_column(String(12))
    questions: Mapped[list] = mapped_column(JSON)
    answers: Mapped[Optional[dict]] = mapped_column(JSON)
    score: Mapped[Optional[int]] = mapped_column(Integer)
    started_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)
    ends_at: Mapped[datetime] = mapped_column(UTCDateTime)
    submitted_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime)


class Script(Base):
    """A written answer and its marking. ``points`` keeps the evidence for every mark."""

    __tablename__ = "scripts"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    question_id: Mapped[str] = mapped_column(ForeignKey("questions.id"))
    text: Mapped[str] = mapped_column(Text, default="")
    photo: Mapped[Optional[str]] = mapped_column(String(60))
    status: Mapped[str] = mapped_column(String(10), index=True)  # marked | review | final
    points: Mapped[list] = mapped_column(JSON, default=list)
    marks: Mapped[Optional[int]] = mapped_column(Integer)
    machine_marks: Mapped[Optional[int]] = mapped_column(Integer)
    confidence: Mapped[Optional[float]] = mapped_column(Float)
    engine: Mapped[str] = mapped_column(String(10), default="")  # rubric | gemini
    comment: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)
    question: Mapped[Question] = relationship()


class Chat(Base):
    __tablename__ = "chats"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    role: Mapped[str] = mapped_column(String(10))
    text: Mapped[str] = mapped_column(EncryptedText)
    sources: Mapped[list] = mapped_column(JSON, default=list)
    at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)


class Usage(Base):
    """Daily counters per student and the cost of each paid model call."""

    __tablename__ = "usage"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    day: Mapped[date] = mapped_column(Date, primary_key=True)
    kind: Mapped[str] = mapped_column(String(10), primary_key=True)  # tutor | mark
    count: Mapped[int] = mapped_column(Integer, default=0)
    cost_paisa: Mapped[int] = mapped_column(Integer, default=0)


class Cached(Base):
    __tablename__ = "tutor_cache"
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[dict] = mapped_column(JSON)
    hits: Mapped[int] = mapped_column(Integer, default=0)


class Xp(Base):
    __tablename__ = "xp"
    __table_args__ = (UniqueConstraint("user_id", "key"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    key: Mapped[str] = mapped_column(String(80))
    amount: Mapped[int] = mapped_column(Integer)
    day: Mapped[date] = mapped_column(Date, index=True)


class Flag(Base):
    __tablename__ = "flags"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    question_id: Mapped[str] = mapped_column(ForeignKey("questions.id"))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    note: Mapped[str] = mapped_column(String(500))
    open: Mapped[bool] = mapped_column(Boolean, default=True)
    at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)
    question: Mapped[Question] = relationship()
