from app.core.sessions import (
    AuthSession,
    credential_fingerprint,
    generate_session_token,
    token_hash,
)
from app.modules.auth.application.dto import LoginRequest, LoginResult
from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    InvalidCredentials,
    InvalidSession,
)
from app.modules.auth.application.ports import PasswordService, SessionStore
from app.modules.auth.domain.enums import UserStatus
from app.modules.auth.domain.repositories import UserRepository
from app.shared.result import Err, Ok, Result


class LoginUseCase:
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

    def execute(
        self, request: LoginRequest
    ) -> Result[
        LoginResult, InvalidCredentials | InvalidSession | AuthenticationUnavailable
    ]:
        user = self.users.get_user_by_email(request.email)
        # Missing users still perform Argon2 verification to reduce timing leakage.
        if not self.passwords.verify(
            request.password, user.password_hash if user else None
        ):
            return Err(InvalidCredentials())
        if user is None or user.status != UserStatus.ACTIVE:
            return Err(InvalidCredentials())
        version = self.sessions.get_version(user.id)
        if isinstance(version, Err):
            return Err(version.error)
        token = generate_session_token()
        hashed_token = token_hash(token)
        if isinstance(hashed_token, Err):
            return Err(hashed_token.error)
        session = AuthSession(
            user.id, credential_fingerprint(user.password_hash), version.value
        )
        created = self.sessions.create(hashed_token.value, session, self.ttl_seconds)
        if isinstance(created, Err):
            return Err(created.error)
        if not created.value:
            return Err(InvalidCredentials())
        return Ok(LoginResult(access_token=token, expires_in=self.ttl_seconds))
