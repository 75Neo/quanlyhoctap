from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Result, Success

from app.core.sessions import token_hash
from app.modules.auth.application.errors import AuthenticationUnavailable
from app.modules.auth.application.ports import SessionStore


@dataclass(frozen=True, slots=True)
class Logout:
    token: str | None


class LogoutHandler:
    def __init__(self, sessions: SessionStore) -> None:
        self.sessions = sessions

    def handle(self, command: Logout) -> Result[None, AuthenticationUnavailable]:
        if command.token is None:
            return Success(None)

        def delete_session(
            hashed_token: str,
        ) -> Result[None, AuthenticationUnavailable]:
            return self.sessions.get(hashed_token).bind(
                lambda session: (
                    self.sessions.delete(hashed_token, session.user_id)
                    if session is not None
                    else Success(None)
                )
            )

        hashed = token_hash(command.token)
        if not is_successful(hashed):
            return Success(None)
        return delete_session(hashed.unwrap())
