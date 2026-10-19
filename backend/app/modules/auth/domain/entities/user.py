from dataclasses import dataclass
from datetime import datetime

from app.modules.auth.domain.types import Role, UserStatus


@dataclass()
class User:
    id: str
    role: Role
    email: str
    password_hash: str
    full_name: str
    status: UserStatus
    created_at: datetime
    updated_at: datetime
