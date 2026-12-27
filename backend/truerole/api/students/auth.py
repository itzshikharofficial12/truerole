"""Who is signed in. Owner: Dev 3.

Other areas use these two as FastAPI dependencies:

    student: Annotated[Student, Depends(current_student)]
    router = APIRouter(dependencies=[Depends(require_admin)])
"""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends, HTTPException, Request, Response
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from truerole.config import settings
from truerole.db import get_session
from truerole.models.students import Student, StudentSession

SESSION_COOKIE = "truerole_session"
SESSION_LENGTH = timedelta(days=7)

Database = Annotated[Session, Depends(get_session)]


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def cookie_options() -> dict[str, bool | str]:
    # Browsers refuse Secure cookies over plain http, which local development uses.
    return {
        "httponly": True,
        "samesite": "lax",
        "secure": settings.api_origin.startswith("https://"),
    }


def start_session(db: Session, student: Student, response: Response) -> None:
    now = datetime.now(UTC)
    token = secrets.token_urlsafe(32)
    db.execute(
        delete(StudentSession).where(
            StudentSession.student_id == student.id, StudentSession.expires_at <= now
        )
    )
    db.add(
        StudentSession(
            token_hash=_hash(token), student_id=student.id, expires_at=now + SESSION_LENGTH
        )
    )
    db.commit()
    response.set_cookie(
        SESSION_COOKIE, token, max_age=int(SESSION_LENGTH.total_seconds()), **cookie_options()
    )


def end_session(db: Session, request: Request, response: Response) -> None:
    if token := request.cookies.get(SESSION_COOKIE):
        db.execute(delete(StudentSession).where(StudentSession.token_hash == _hash(token)))
        db.commit()
    response.delete_cookie(SESSION_COOKIE, **cookie_options())


def same_origin(request: Request) -> None:
    """Refuse a change that another website asked the browser to make."""
    origin = request.headers.get("origin")
    if request.method not in {"GET", "HEAD"} and origin not in {None, settings.web_origin}:
        raise HTTPException(status_code=403)


def current_student(
    request: Request, db: Database, _: Annotated[None, Depends(same_origin)]
) -> Student:
    token = request.cookies.get(SESSION_COOKIE)
    student = token and db.scalar(
        select(Student)
        .join(StudentSession)
        .where(
            StudentSession.token_hash == _hash(token),
            StudentSession.expires_at > datetime.now(UTC),
        )
    )
    if not student:
        raise HTTPException(status_code=401)
    return student


def require_admin(student: Annotated[Student, Depends(current_student)]) -> Student:
    if not student.is_admin:
        raise HTTPException(status_code=403)
    return student
