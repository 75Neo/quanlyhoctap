from uuid import UUID

from app.modules.auth.domain.entities import User
from app.modules.auth.infrastructure.persistence.models import SqlModelUser


class SqlModelUserMapper:
    @staticmethod
    def to_persistence_id(user_id: str) -> UUID:
        return UUID(user_id)

    @staticmethod
    def to_model(user: User) -> SqlModelUser:
        return SqlModelUser.model_validate(user, from_attributes=True)

    @staticmethod
    def to_domain(user: SqlModelUser) -> User:
        return User(
            id=str(user.id),
            role=user.role,
            username=user.username,
            email=user.email,
            password_hash=user.password_hash,
            full_name=user.full_name,
            status=user.status,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )
