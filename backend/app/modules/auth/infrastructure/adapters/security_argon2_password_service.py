import secrets
from typing import Never

from argon2.exceptions import HashingError

from app.modules.auth.application.use_cases.errors import AuthenticationUnavailable
from app.modules.auth.infrastructure.adapters.security_password import (
    hash_password,
    verify_password,
)
from app.shared.result import Result


class Argon2PasswordService:
    def __init__(self) -> None:
        self._dummy_hash = hash_password(secrets.token_urlsafe(32)).match(
            ok=lambda value: value, err=_raise_hashing_error
        )

    def verify(self, password: str, password_hash: str | None) -> bool:
        result = verify_password(password, password_hash or self._dummy_hash)
        return result.is_ok() and password_hash is not None

    def hash(self, password: str) -> Result[str, AuthenticationUnavailable]:
        return hash_password(password).map_error(lambda _: AuthenticationUnavailable())


def _raise_hashing_error(error: HashingError) -> Never:
    raise error
