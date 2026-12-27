import base64
import json
import time
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select, update
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from truerole.api.students import google
from truerole.api.students.auth import SESSION_COOKIE, require_admin
from truerole.api.students.auth_routes import ATTEMPT_COOKIE
from truerole.config import settings
from truerole.db import Base, get_session
from truerole.main import app
from truerole.models.students import Student, StudentSession

EMAIL = "asha@college.example"


@pytest.fixture
def db(monkeypatch) -> Iterator[Session]:
    # SQLite in memory: CI has no Postgres, and these two tables use nothing specific to it.
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine, tables=[Student.__table__, StudentSession.__table__])
    for name, value in {
        "environment": "local",
        "dev_sign_in": False,
        "google_client_id": "client",
        "google_client_secret": "very-secret",
        "allowed_email_domain": "college.example",
        "api_origin": "http://testserver",
        "web_origin": "http://web.example",
    }.items():
        monkeypatch.setattr(settings, name, value)
    with Session(engine, expire_on_commit=False) as session:
        app.dependency_overrides[get_session] = lambda: session
        yield session
    app.dependency_overrides.clear()


@pytest.fixture
def client(db) -> TestClient:
    return TestClient(app, follow_redirects=False)


def sign_in(client: TestClient, monkeypatch, state: str | None = None, **changes) -> str:
    """Go through Google's answer and return where the browser ends up."""
    asked = parse_qs(urlparse(client.get("/auth/login").headers["location"]).query)
    claims = {
        "iss": "https://accounts.google.com",
        "aud": "client",
        "exp": time.time() + 60,
        "nonce": asked["nonce"][0],
        "sub": "g-1",
        "email": EMAIL,
        "email_verified": True,
        "hd": "college.example",
    } | changes
    claims = {key: value for key, value in claims.items() if value is not None}
    token = f"h.{base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip('=')}.s"

    def post(url: str, data: dict, timeout: float) -> httpx.Response:
        assert url == google.TOKEN_URL
        assert len(data["code_verifier"]) >= 43
        return httpx.Response(200, json={"id_token": token}, request=httpx.Request("POST", url))

    monkeypatch.setattr(google.httpx, "post", post)
    query = {"code": "abc", "state": asked["state"][0] if state is None else state}
    return client.get("/auth/callback", params=query).headers["location"]


def test_a_college_student_signs_in_and_out(client, db, monkeypatch) -> None:
    assert client.get("/auth/me").status_code == 401
    assert sign_in(client, monkeypatch) == "http://web.example/feed"
    assert client.get("/auth/me").json() == {"email": EMAIL, "is_admin": False}

    token = client.cookies[SESSION_COOKIE]
    assert token not in db.scalars(select(StudentSession.token_hash)).all()
    assert client.post("/auth/logout").status_code == 200
    client.cookies.set(SESSION_COOKIE, token)  # an old copy of the cookie is useless
    assert client.get("/auth/me").status_code == 401


def test_the_same_person_keeps_one_account(client, db, monkeypatch) -> None:
    sign_in(client, monkeypatch)
    sign_in(client, monkeypatch, email="Asha.New@College.example")
    assert db.scalars(select(Student.email)).all() == ["asha.new@college.example"]


@pytest.mark.parametrize(
    "changes",
    [
        {"email": "asha@gmail.com"},
        {"email": "asha@evilcollege.example"},
        {"email": "asha@sub.college.example"},
        {"email": "asha@college.example@gmail.com"},
        {"email_verified": False},
        {"email_verified": None},
        {"hd": None},
    ],
)
def test_people_outside_the_college_are_refused(client, db, monkeypatch, changes) -> None:
    assert sign_in(client, monkeypatch, **changes).endswith("/login?error=not_allowed")
    assert db.scalar(select(func.count()).select_from(Student)) == 0
    assert client.get("/auth/me").status_code == 401


def test_an_unset_domain_refuses_everyone(client, monkeypatch) -> None:
    monkeypatch.setattr(settings, "allowed_email_domain", "")
    assert sign_in(client, monkeypatch).endswith("error=not_allowed")


@pytest.mark.parametrize(
    "changes",
    [
        {"aud": "another-app"},
        {"iss": "https://evil.example"},
        {"nonce": "replayed"},
        {"exp": 1},
        {"exp": None},
        {"sub": None},
        {"email": None},
    ],
)
def test_a_token_for_something_else_is_refused(client, monkeypatch, changes) -> None:
    assert sign_in(client, monkeypatch, **changes).endswith("error=failed")


def test_a_reused_email_does_not_open_the_old_account(client, db, monkeypatch) -> None:
    sign_in(client, monkeypatch)
    newcomer = TestClient(app, follow_redirects=False)
    assert sign_in(newcomer, monkeypatch, sub="g-2").endswith("error=failed")
    assert db.scalars(select(Student.google_sub)).all() == ["g-1"]


def test_an_answer_this_browser_did_not_ask_for_is_refused(client, monkeypatch) -> None:
    assert sign_in(client, monkeypatch, state="forged").endswith("error=expired")
    assert sign_in(client, monkeypatch, state="").endswith("error=expired")
    fresh = TestClient(app, follow_redirects=False)
    answer = fresh.get("/auth/callback", params={"code": "abc", "state": ""})
    assert answer.headers["location"].endswith("error=expired")


def test_cancelling_and_google_failing(client, monkeypatch, caplog) -> None:
    state = client.get("/auth/login").cookies[ATTEMPT_COOKIE].split(".")[0]
    answer = client.get("/auth/callback", params={"error": "access_denied", "state": state})
    assert answer.headers["location"].endswith("error=cancelled")

    state = client.get("/auth/login").cookies[ATTEMPT_COOKIE].split(".")[0]
    down = httpx.Response(500, request=httpx.Request("POST", google.TOKEN_URL))
    monkeypatch.setattr(google.httpx, "post", lambda *_, **__: down)
    answer = client.get("/auth/callback", params={"code": "abc", "state": state})
    assert answer.headers["location"].endswith("error=failed")
    assert "very-secret" not in caplog.text


def test_sign_in_says_when_google_is_not_set_up(client, monkeypatch) -> None:
    monkeypatch.setattr(settings, "google_client_secret", "")
    assert client.get("/auth/login").headers["location"].endswith("error=unavailable")


def test_an_expired_session_is_signed_out(client, db, monkeypatch) -> None:
    sign_in(client, monkeypatch)
    db.execute(update(StudentSession).values(expires_at=datetime.now(UTC) - timedelta(seconds=1)))
    db.commit()
    assert client.get("/auth/me").status_code == 401


@pytest.mark.parametrize(("origin", "secure"), [("http://testserver", 0), ("https://api.x", 1)])
def test_cookies_are_hidden_from_scripts_and_other_sites(
    client, monkeypatch, origin, secure
) -> None:
    monkeypatch.setattr(settings, "api_origin", origin)
    cookie = client.get("/auth/login").headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie
    assert ("secure" in cookie.split("; ")) == bool(secure)


def test_another_website_cannot_sign_a_student_out(client, monkeypatch) -> None:
    sign_in(client, monkeypatch)
    bad = client.post("/auth/logout", headers={"Origin": "https://evil.example"})
    assert bad.status_code == 403
    assert client.get("/auth/me").status_code == 200
    good = client.post("/auth/logout", headers={"Origin": "http://web.example"})
    assert good.status_code == 200


def test_development_sign_in_needs_both_settings(client, monkeypatch) -> None:
    body = {"email": "Dev@Example.com"}
    assert client.post("/auth/dev", json=body).status_code == 404
    monkeypatch.setattr(settings, "dev_sign_in", True)
    monkeypatch.setattr(settings, "environment", "staging")
    assert client.post("/auth/dev", json=body).status_code == 404
    monkeypatch.setattr(settings, "environment", "local")
    assert client.post("/auth/dev", json=body).json()["email"] == "dev@example.com"
    assert client.get("/auth/me").status_code == 200


def test_only_admins_pass_the_admin_check(client, db, monkeypatch) -> None:
    admin_app = FastAPI(dependencies=[Depends(require_admin)])
    admin_app.get("/x")(lambda: "ok")
    admin_app.dependency_overrides[get_session] = lambda: db
    browser = TestClient(admin_app)
    assert browser.get("/x").status_code == 401
    sign_in(client, monkeypatch)
    browser.cookies = client.cookies
    assert browser.get("/x").status_code == 403
    db.execute(update(Student).values(is_admin=True))
    db.commit()
    db.expire_all()
    assert browser.get("/x").status_code == 200
