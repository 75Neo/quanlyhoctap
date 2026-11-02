import secrets
from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.core.sessions import credential_fingerprint, token_hash
from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    InvalidSession,
)
from app.modules.auth.application.ports import SessionStore
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import SIGN_IN_STATUSES


@dataclass(frozen=True, slots=True)
class Authenticate:
    token: str


class AuthenticateHandler:
    def __init__(self, users: UserRepository, sessions: SessionStore) -> None:
        self.users = users
        self.sessions = sessions

    def handle(
        self, query: Authenticate
    ) -> Result[User, InvalidSession | AuthenticationUnavailable]:
        hashed = token_hash(query.token)
        if not is_successful(hashed):
            return Failure(hashed.failure())
        found = self.sessions.get(hashed.unwrap())
        if not is_successful(found):
            return Failure(found.failure())
        session = found.unwrap()
        if session is None:
            return Failure(InvalidSession())
        user = self.users.get_user_by_id(session.user_id)
        if user is None:
            return Failure(InvalidSession())
        if user.status not in SIGN_IN_STATUSES or not secrets.compare_digest(
            session.credential_fingerprint,
            credential_fingerprint(user.password_hash),
        ):
            return Failure(InvalidSession())
        return Success(user)
