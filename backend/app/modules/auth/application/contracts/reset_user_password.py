from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ResetUserPasswordRequest:
    user_id: str
    new_password: str = field(repr=False)
