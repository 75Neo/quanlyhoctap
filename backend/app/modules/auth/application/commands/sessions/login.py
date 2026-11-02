from dataclasses import dataclass, field

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.core.sessions import (
    AuthSession,
    credential_fingerprint,
    generate_session_token,
    token_hash,
)
from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    InvalidCredentials,
    InvalidSession,
)
from app.modules.auth.application.ports import PasswordService, SessionStore
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import SIGN_IN_STATUSES


@dataclass(frozen=True, slots=True)
class LoginResult:
    access_token: str = field(repr=False)
    expires_in: int


@dataclass(frozen=True, slots=True)
class Login:
    email: str
    password: str = field(repr=False)


class LoginHandler:
    def __init__(
        self,
        users: UserRepository,
        sessions: SessionStore,
        passwords: PasswordService,
        ttl_seconds: int,
    ) -> None:
        self.users = users
        self.sessions = sessions
        self.passwords = passwords
        self.ttl_seconds = ttl_seconds

    def handle(
        self, command: Login
    ) -> Result[
        LoginResult, InvalidCredentials | InvalidSession | AuthenticationUnavailable
    ]:
        user = self.users.get_user_by_email(command.email)
        # Missing users still perform Argon2 verification to reduce timing leakage.
        if not self.passwords.verify(
            command.password, user.password_hash if user else None
        ):
            return Failure(InvalidCredentials())
        if user is None or user.status not in SIGN_IN_STATUSES:
            return Failure(InvalidCredentials())

        version = self.sessions.get_version(user.id)
        if not is_successful(version):
            return Failure(version.failure())
        token = generate_session_token()
        hashed = token_hash(token)
        if not is_successful(hashed):
            return Failure(hashed.failure())
        session = AuthSession(
            user.id, credential_fingerprint(user.password_hash), version.unwrap()
        )
        created = self.sessions.create(hashed.unwrap(), session, self.ttl_seconds)
        if not is_successful(created):
            return Failure(created.failure())
        if not created.unwrap():
            return Failure(InvalidCredentials())
        return Success(LoginResult(access_token=token, expires_in=self.ttl_seconds))
