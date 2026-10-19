from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class LoginRequest:
    email: str
    password: str = field(repr=False)


@dataclass(frozen=True, slots=True)
class LoginResult:
    access_token: str = field(repr=False)
    expires_in: int
