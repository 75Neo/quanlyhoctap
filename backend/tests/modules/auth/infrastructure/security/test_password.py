import pytest
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from returns.result import Success

from app.modules.auth.infrastructure.adapters.security_password import (
    hash_password,
    needs_rehash,
    verify_password,
)
from tests.helpers import expect_err, expect_ok


def test_hash_password_uses_argon2id_and_fresh_salts() -> None:
    first = hash_password("correct-password")
    second = hash_password("correct-password")

    first_hash = expect_ok(first)
    second_hash = expect_ok(second)
    assert first_hash.startswith("$argon2id$")
    assert first_hash != second_hash
    assert verify_password("correct-password", first_hash) == Success(True)
    assert verify_password("correct-password", second_hash) == Success(True)
    assert needs_rehash(first_hash) == Success(False)


def test_verify_password_rejects_wrong_password() -> None:
    hashed = expect_ok(hash_password("correct-password"))

    result = verify_password("wrong-password", hashed)

    error = expect_err(result)
    assert isinstance(error, VerifyMismatchError)


@pytest.mark.parametrize("password_hash", ["", "not-an-argon2-hash"])
def test_invalid_password_hash_returns_errors(password_hash: str) -> None:
    verified = expect_err(verify_password("password", password_hash))
    rehash = expect_err(needs_rehash(password_hash))

    assert isinstance(verified, InvalidHashError)
    assert isinstance(rehash, InvalidHashError)


def test_needs_rehash_detects_outdated_parameters() -> None:
    old_hash = PasswordHasher(time_cost=1, memory_cost=1024, parallelism=1).hash(
        "correct-password"
    )

    assert verify_password("correct-password", old_hash) == Success(True)
    assert needs_rehash(old_hash) == Success(True)
