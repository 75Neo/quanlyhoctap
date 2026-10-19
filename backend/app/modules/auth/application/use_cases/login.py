from app.core.sessions import (
    AuthSession,
    credential_fingerprint,
    generate_session_token,
    token_hash,
)
from app.modules.auth.application.contracts import LoginRequest, LoginResult
from app.modules.auth.application.use_cases.errors import (
    AuthenticationUnavailable,
    InvalidCredentials,
    InvalidSession,
)
from app.modules.auth.application.use_cases.ports import PasswordService, SessionStore
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import UserStatus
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

        def create_session(
            version: int,
        ) -> Result[
            LoginResult, InvalidSession | InvalidCredentials | AuthenticationUnavailable
        ]:
            token = generate_session_token()
            session = AuthSession(
                user.id, credential_fingerprint(user.password_hash), version
            )
            return (
                token_hash(token)
                .and_then(
                    lambda hashed_token: self.sessions.create(
                        hashed_token, session, self.ttl_seconds
                    )
                )
                .and_then(
                    lambda created: (
                        Ok(LoginResult(access_token=token, expires_in=self.ttl_seconds))
                        if created
                        else Err(InvalidCredentials())
                    )
                )
            )

        return self.sessions.get_version(user.id).and_then(create_session)
