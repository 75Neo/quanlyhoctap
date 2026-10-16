import secrets

from app.modules.auth.application.errors import AuthenticationUnavailable
from app.shared.result import Err, Ok, Result

from .password import hash_password, verify_password


class Argon2PasswordService:
    def __init__(self) -> None:
        result = hash_password(secrets.token_urlsafe(32))
        if isinstance(result, Err):
            raise result.error
        self._dummy_hash = result.value

    def verify(self, password: str, password_hash: str | None) -> bool:
        result = verify_password(password, password_hash or self._dummy_hash)
        return isinstance(result, Ok) and password_hash is not None

    def hash(self, password: str) -> Result[str, AuthenticationUnavailable]:
        result = hash_password(password)
        if isinstance(result, Ok):
            return result
        return Err(AuthenticationUnavailable())
