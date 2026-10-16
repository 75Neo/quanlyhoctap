from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session, col, select

from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.infrastructure.persistence.mappers import SqlModelUserMapper
from app.modules.auth.infrastructure.persistence.models import SqlModelUser


class SqlModelUserRepository(UserRepository):
    """User persistence with 1-based pagination and committed writes."""

    def __init__(self, session: Session):
        self.session = session

    def get_users(self, page: int, limit: int) -> list[User]:
        if page < 1 or limit < 1:
            raise ValueError("page and limit must be greater than zero")

        statement = (
            select(SqlModelUser)
            .order_by(col(SqlModelUser.created_at), col(SqlModelUser.id))
            .offset((page - 1) * limit)
            .limit(limit)
        )
        return [
            SqlModelUserMapper.to_domain(user) for user in self.session.exec(statement)
        ]

    def add_user(self, user: User) -> User:
        record = SqlModelUserMapper.to_model(user)
        self.session.add(record)
        self._commit()
        self.session.refresh(record)
        return SqlModelUserMapper.to_domain(record)

    def remove_user(self, user: User) -> User:
        record = self._get_record(user.id)
        removed = SqlModelUserMapper.to_domain(record)
        self.session.delete(record)
        self._commit()
        return removed

    def get_user(self, user_id: str) -> User:
        return SqlModelUserMapper.to_domain(self._get_record(user_id))

    def update_user(self, user: User) -> User:
        record = self._get_record(user.id)
        updated = SqlModelUserMapper.to_model(user)
        for field in (
            "role",
            "username",
            "email",
            "password_hash",
            "full_name",
            "status",
        ):
            setattr(record, field, getattr(updated, field))
        self._commit()
        self.session.refresh(record)
        return SqlModelUserMapper.to_domain(record)

    def _get_record(self, user_id: str) -> SqlModelUser:
        record = self.session.get(
            SqlModelUser, SqlModelUserMapper.to_persistence_id(user_id)
        )
        if record is None:
            raise LookupError(f"User {user_id} not found")
        return record

    def _commit(self) -> None:
        try:
            self.session.commit()
        except SQLAlchemyError:
            self.session.rollback()
            raise
