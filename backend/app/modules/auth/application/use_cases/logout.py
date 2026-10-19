from app.core.sessions import token_hash
from app.modules.auth.application.use_cases.errors import AuthenticationUnavailable
from app.modules.auth.application.use_cases.ports import SessionStore
from app.shared.result import Ok, Result


class LogoutUseCase:
    def __init__(self, sessions: SessionStore) -> None:
        self.sessions = sessions

    def execute(self, token: str | None) -> Result[None, AuthenticationUnavailable]:
        if token is None:
            return Ok(None)

        def delete_session(
            hashed_token: str,
        ) -> Result[None, AuthenticationUnavailable]:
            return self.sessions.get(hashed_token).and_then(
                lambda session: (
                    self.sessions.delete(hashed_token, session.user_id)
                    if session is not None
                    else Ok(None)
                )
            )

        return token_hash(token).match(ok=delete_session, err=lambda _: Ok(None))
