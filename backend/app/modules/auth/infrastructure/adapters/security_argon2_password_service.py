import secrets
from typing import Never

from argon2.exceptions import HashingError
from returns.pipeline import is_successful
from returns.result import Result

from app.modules.auth.application.errors import AuthenticationUnavailable
from app.modules.auth.infrastructure.adapters.security_password import (
    hash_password,
    verify_password,
)


class Argon2PasswordService:
    def __init__(self) -> None:
        dummy = hash_password(secrets.token_urlsafe(32))
        if not is_successful(dummy):
            _raise_hashing_error(dummy.failure())
        self._dummy_hash = dummy.unwrap()

    def verify(self, password: str, password_hash: str | None) -> bool:
        result = verify_password(password, password_hash or self._dummy_hash)
        return is_successful(result) and password_hash is not None

    def hash(self, password: str) -> Result[str, AuthenticationUnavailable]:
        return hash_password(password).alt(lambda _: AuthenticationUnavailable())


def _raise_hashing_error(error: HashingError) -> Never:
    raise error
