"""Opaque session-token generation, validation, and fingerprints."""

import hashlib
import re
import secrets

from returns.result import Failure, Result, Success

from .errors import InvalidSession


def generate_session_token() -> str:
    return secrets.token_urlsafe(32)


def credential_fingerprint(password_hash: str) -> str:
    return hashlib.sha256(password_hash.encode()).hexdigest()


def token_hash(token: str) -> Result[str, InvalidSession]:
    if re.fullmatch(r"[A-Za-z0-9_-]{43}", token) is None:
        return Failure(InvalidSession())
    return Success(hashlib.sha256(token.encode()).hexdigest())
