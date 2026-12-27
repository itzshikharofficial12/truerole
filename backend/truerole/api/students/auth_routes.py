"""Routes for /auth: sign in, sign out, who am I. Owner: Dev 3."""

import logging
import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from truerole.api.students import google
from truerole.api.students.auth import (
    Database,
    cookie_options,
    current_student,
    end_session,
    same_origin,
    start_session,
)
from truerole.config import settings
from truerole.models.students import Student

logger = logging.getLogger(__name__)
router = APIRouter()

# Ties Google's answer to the browser that asked: state, nonce and PKCE verifier.
ATTEMPT_COOKIE = "truerole_sign_in"
ATTEMPT_SECONDS = 600


class Me(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: str
    is_admin: bool


class DevSignIn(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+$", max_length=254)


def _back_to_sign_in(error: str) -> RedirectResponse:
    response = RedirectResponse(f"{settings.web_origin}/login?error={error}", status_code=303)
    response.delete_cookie(ATTEMPT_COOKIE, **cookie_options())
    return response


@router.get("/login")
def login() -> RedirectResponse:
    if not google.is_configured():
        return _back_to_sign_in("unavailable")
    attempt = [secrets.token_urlsafe(32) for _ in range(3)]
    response = RedirectResponse(google.sign_in_url(*attempt), status_code=303)
    response.set_cookie(
        ATTEMPT_COOKIE, ".".join(attempt), max_age=ATTEMPT_SECONDS, **cookie_options()
    )
    return response


def _student_for(db: Session, user: google.GoogleUser) -> Student:
    student = db.scalar(select(Student).where(Student.google_sub == user.sub))
    if student is None:
        student = db.scalar(select(Student).where(Student.email == user.email))
        if student is None:
            student = Student()
            db.add(student)
        elif student.google_sub is not None:
            # The college gave this address to someone new. They must not get the old account.
            raise google.SignInError("email belongs to another Google account")
    student.google_sub, student.email = user.sub, user.email
    db.flush()
    return student


@router.get("/callback")
def callback(
    request: Request, db: Database, code: str = "", state: str = "", error: str = ""
) -> RedirectResponse:
    attempt = request.cookies.get(ATTEMPT_COOKIE, "").split(".")
    if len(attempt) != 3 or not secrets.compare_digest(attempt[0].encode(), state.encode()):
        return _back_to_sign_in("expired")
    if error or not code:
        return _back_to_sign_in("cancelled")
    _, nonce, verifier = attempt
    response = RedirectResponse(f"{settings.web_origin}/feed", status_code=303)
    try:
        user = google.check_id_token(google.fetch_id_token(code, verifier), nonce)
        start_session(db, _student_for(db, user), response)
    except google.NotAllowedError:
        return _back_to_sign_in("not_allowed")
    except (google.SignInError, IntegrityError) as failure:
        db.rollback()
        # No personal data in the log: a database error's text would include the email.
        reason = failure if isinstance(failure, google.SignInError) else type(failure).__name__
        logger.warning("sign-in failed: %s", reason)
        return _back_to_sign_in("failed")
    response.delete_cookie(ATTEMPT_COOKIE, **cookie_options())
    return response


@router.post("/logout", dependencies=[Depends(same_origin)])
def logout(request: Request, response: Response, db: Database) -> dict[str, str]:
    end_session(db, request, response)
    return {"status": "signed out"}


@router.get("/me")
def me(student: Annotated[Student, Depends(current_student)]) -> Me:
    return Me.model_validate(student)


@router.post("/dev", dependencies=[Depends(same_origin)])
def dev_sign_in(body: DevSignIn, response: Response, db: Database) -> Me:
    """Sign in without Google, for development only."""
    if settings.environment != "local" or not settings.dev_sign_in:
        raise HTTPException(status_code=404)
    email = body.email.lower()
    student = db.scalar(select(Student).where(Student.email == email))
    if student is None:
        student = Student(email=email)
        db.add(student)
        db.flush()
    start_session(db, student, response)
    return Me.model_validate(student)
