import hashlib
import re

import pytest
from returns.pipeline import is_successful
from returns.result import Failure, Success

from app.core.sessions.errors import InvalidSession
from app.core.sessions.tokens import (
    credential_fingerprint,
    generate_session_token,
    token_hash,
)


def test_generate_session_token() -> None:
    token = generate_session_token()

    assert re.fullmatch(r"[A-Za-z0-9_-]{43}", token)
    assert is_successful(token_hash(token))


def test_credential_fingerprint() -> None:
    assert credential_fingerprint("abc") == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )
    assert credential_fingerprint("abc") != credential_fingerprint("def")


@pytest.mark.parametrize("token", ["A" * 43, "-_" * 21 + "a"])
def test_token_hash_accepts_valid_tokens(token: str) -> None:
    assert token_hash(token) == Success(hashlib.sha256(token.encode()).hexdigest())


@pytest.mark.parametrize(
    "token",
    [
        "",
        "A" * 42,
        "A" * 44,
        " " + "A" * 42,
        "+" + "A" * 42,
        "/" + "A" * 42,
        "é" * 43,
        "A" * 43 + "\n",
    ],
)
def test_token_hash_rejects_invalid_tokens(token: str) -> None:
    assert token_hash(token) == Failure(InvalidSession())
