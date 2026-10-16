from app.core.sessions import token_hash
from app.modules.auth.application.errors import AuthenticationUnavailable
from app.modules.auth.application.ports import SessionStore
from app.shared.result import Err, Ok, Result


class LogoutUseCase:
    def __init__(self, sessions: SessionStore) -> None:
        self.sessions = sessions

    def execute(self, token: str | None) -> Result[None, AuthenticationUnavailable]:
        if token is None:
            return Ok(None)
        hashed_token = token_hash(token)
        if isinstance(hashed_token, Err):
            return Ok(None)
        stored_session = self.sessions.get(hashed_token.value)
        if isinstance(stored_session, Err):
            return Err(stored_session.error)
        if stored_session.value is None:
            return Ok(None)
        return self.sessions.delete(hashed_token.value, stored_session.value.user_id)
