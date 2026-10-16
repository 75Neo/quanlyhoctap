from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AuthSession:
    user_id: str
    credential_fingerprint: str
    version: int
