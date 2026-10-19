import secrets

from app.core.sessions import AuthSession, credential_fingerprint, token_hash
from app.modules.auth.application.use_cases.errors import (
    AuthenticationUnavailable,
    InvalidSession,
)
from app.modules.auth.application.use_cases.ports import SessionStore
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import UserStatus
from app.shared.result import Err, Ok, Result


class AuthenticateUseCase:
    def __init__(self, users: UserRepository, sessions: SessionStore) -> None:
        self.users = users
        self.sessions = sessions

    def execute(
        self, token: str
    ) -> Result[User, InvalidSession | AuthenticationUnavailable]:
        def authenticate_session(
            session: AuthSession | None,
        ) -> Result[User, InvalidSession]:
            if session is None:
                return Err(InvalidSession())
            user = self.users.get_user_by_id(session.user_id)
            if user is None:
                return Err(InvalidSession())
            if user.status != UserStatus.ACTIVE or not secrets.compare_digest(
                session.credential_fingerprint,
                credential_fingerprint(user.password_hash),
            ):
                return Err(InvalidSession())
            return Ok(user)

        return token_hash(token).and_then(
            lambda hashed_token: self.sessions.get(hashed_token).and_then(
                authenticate_session
            )
        )
