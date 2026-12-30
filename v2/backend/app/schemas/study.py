"""Request bodies and the level/subject lists for the student routes."""
from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field, field_validator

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


class SettingsIn(BaseModel):
    nickname: str = Field(min_length=1, max_length=40)
    level: str
    subjects: list[str] = Field(min_length=1)
    exam_date: date | None = None
    on_board: bool


class Answer(BaseModel):
    id: str = Field(min_length=8, max_length=40)
    question_id: str
    chosen: int = Field(ge=0, le=5)


class AnswersIn(BaseModel):
    answers: list[Answer] = Field(max_length=200)


class ExamIn(BaseModel):
    subject: str
    count: int = Field(8, ge=4, le=20)


class SubmitIn(BaseModel):
    answers: dict[str, int]


class AskIn(BaseModel):
    text: str = Field(min_length=1, max_length=800)
    lang: str = Field("en", pattern="^(en|bn)$")


class ResultIn(BaseModel):
    value: float


class FlagIn(BaseModel):
    note: str = Field(min_length=3, max_length=500)
