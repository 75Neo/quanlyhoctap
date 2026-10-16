import pytest
from app.modules.auth.infrastructure.security.password import (
    hash_password,
    needs_rehash,
    verify_password,
)
from app.shared.result import Err, Ok
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError


def test_hash_password_uses_argon2id_and_fresh_salts() -> None:
    first = hash_password("correct-password")
    second = hash_password("correct-password")

    assert isinstance(first, Ok)
    assert isinstance(second, Ok)
    assert first.value.startswith("$argon2id$")
    assert first.value != second.value
    assert verify_password("correct-password", first.value) == Ok(True)
    assert verify_password("correct-password", second.value) == Ok(True)
    assert needs_rehash(first.value) == Ok(False)


def test_verify_password_rejects_wrong_password() -> None:
    hashed = hash_password("correct-password")
    assert isinstance(hashed, Ok)

    result = verify_password("wrong-password", hashed.value)

    assert isinstance(result, Err)
    assert isinstance(result.error, VerifyMismatchError)


@pytest.mark.parametrize("password_hash", ["", "not-an-argon2-hash"])
def test_invalid_password_hash_returns_errors(password_hash: str) -> None:
    verified = verify_password("password", password_hash)
    rehash = needs_rehash(password_hash)

    assert isinstance(verified, Err)
    assert isinstance(verified.error, InvalidHashError)
    assert isinstance(rehash, Err)
    assert isinstance(rehash.error, InvalidHashError)


def test_needs_rehash_detects_outdated_parameters() -> None:
    old_hash = PasswordHasher(time_cost=1, memory_cost=1024, parallelism=1).hash(
        "correct-password"
    )

    assert verify_password("correct-password", old_hash) == Ok(True)
    assert needs_rehash(old_hash) == Ok(True)
