import secrets

from app.core.sessions import credential_fingerprint, token_hash
from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    InvalidSession,
)
from app.modules.auth.application.ports import SessionStore
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.enums import UserStatus
from app.modules.auth.domain.repositories import UserRepository
from app.shared.result import Err, Ok, Result


class AuthenticateUseCase:
    def __init__(self, users: UserRepository, sessions: SessionStore) -> None:
        self.users = users
        self.sessions = sessions

    def execute(
        self, token: str
    ) -> Result[User, InvalidSession | AuthenticationUnavailable]:
        hashed_token = token_hash(token)
        if isinstance(hashed_token, Err):
            return Err(hashed_token.error)
        stored_session = self.sessions.get(hashed_token.value)
        if isinstance(stored_session, Err):
            return Err(stored_session.error)
        session = stored_session.value
        if session is None:
            return Err(InvalidSession())
        try:
            user = self.users.get_user(session.user_id)
        except LookupError:
            return Err(InvalidSession())
        if user.status != UserStatus.ACTIVE or not secrets.compare_digest(
            session.credential_fingerprint, credential_fingerprint(user.password_hash)
        ):
            return Err(InvalidSession())
        return Ok(user)
