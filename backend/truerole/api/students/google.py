"""Google sign-in (OpenID Connect, authorization code with PKCE). Owner: Dev 3."""

import base64
import hashlib
import json
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode

import httpx

from truerole.config import settings

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
ISSUERS = {"https://accounts.google.com", "accounts.google.com"}
TIMEOUT_SECONDS = 10.0


class SignInError(Exception):
    """Google did not confirm who this is."""


class NotAllowedError(SignInError):
    """Google confirmed the person, but they are not from the college."""


@dataclass(frozen=True)
class GoogleUser:
    sub: str
    email: str


def is_configured() -> bool:
    return bool(settings.google_client_id and settings.google_client_secret)


def redirect_uri() -> str:
    return f"{settings.api_origin}/auth/callback"


def sign_in_url(state: str, nonce: str, verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode()).digest()
    query = {
        "client_id": settings.google_client_id,
        "redirect_uri": redirect_uri(),
        "response_type": "code",
        "scope": "openid email",
        "state": state,
        "nonce": nonce,
        "code_challenge": base64.urlsafe_b64encode(digest).rstrip(b"=").decode(),
        "code_challenge_method": "S256",
        "prompt": "select_account",
    }
    if settings.allowed_email_domain:
        query["hd"] = settings.allowed_email_domain  # a hint only; the answer is checked below
    return f"{AUTH_URL}?{urlencode(query)}"


def fetch_id_token(code: str, verifier: str) -> str:
    try:
        response = httpx.post(
            TOKEN_URL,
            data={
                "code": code,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": redirect_uri(),
                "grant_type": "authorization_code",
                "code_verifier": verifier,
            },
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return str(response.json()["id_token"])
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
        # The type only: the request holds the client secret.
        raise SignInError(f"token request failed: {type(error).__name__}") from None


def _claims(id_token: str) -> dict[str, Any]:
    try:
        payload = id_token.split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    except (IndexError, ValueError) as error:
        raise SignInError("unreadable ID token") from error
    if not isinstance(claims, dict):
        raise SignInError("unreadable ID token")
    return claims


def check_id_token(id_token: str, nonce: str) -> GoogleUser:
    """Check the claims of a token that came straight from `fetch_id_token`.

    The signature is not checked. OpenID Connect allows that only because the token comes directly
    from Google over TLS. Never pass in a token that a browser sent.
    """
    claims = _claims(id_token)
    expires = claims.get("exp")
    if (
        claims.get("iss") not in ISSUERS
        or claims.get("aud") != settings.google_client_id
        or claims.get("nonce") != nonce
        or not isinstance(expires, int | float)
        or expires <= time.time()
    ):
        raise SignInError("ID token is not for this sign-in")
    sub, email = claims.get("sub"), claims.get("email")
    if not isinstance(sub, str) or not sub or not isinstance(email, str):
        raise SignInError("ID token does not name a person")
    email = email.strip().lower()
    allowed = settings.allowed_email_domain.strip().lower()
    if (
        not allowed  # an unset domain must not let everyone in
        or claims.get("email_verified") is not True
        or not claims.get("hd")  # absent when no college account manages this address
        or email.rpartition("@")[2] != allowed
    ):
        raise NotAllowedError("not a college account")
    return GoogleUser(sub=sub, email=email)
