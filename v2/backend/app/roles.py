"""Who administers this product, and the staff roles they can add."""
from sqlalchemy.orm import Session

from app.core.accounts import User

ADMIN = "admin"
STAFF: dict[str, dict] = {
    "teacher": {"en": "Teacher", "bn": "শিক্ষক", "scope_en": None, "scope_bn": None},
    "admin": {"en": "Administrator", "bn": "প্রশাসক", "scope_en": None, "scope_bn": None},
}


def after_create(db: Session, user: User) -> None:
    pass
