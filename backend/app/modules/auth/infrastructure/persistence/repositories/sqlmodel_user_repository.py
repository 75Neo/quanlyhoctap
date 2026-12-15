from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql.elements import ColumnElement
from sqlmodel import Session, col, func, select, update

from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import Role, UserStatus
from app.modules.auth.infrastructure.persistence.mappers import SqlModelUserMapper
from app.modules.auth.infrastructure.persistence.models import SqlModelUser


class SqlModelUserRepository(UserRepository):
    """User persistence with 1-based pagination and committed writes."""

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _filters(
        search: str | None, status: UserStatus | None, role: Role | None
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if search and (term := search.strip()):
            conditions.append(
                or_(
                    col(SqlModelUser.full_name).icontains(term, autoescape=True),
                    col(SqlModelUser.email).icontains(term, autoescape=True),
                )
            )
        if status is not None:
            conditions.append(col(SqlModelUser.status) == status)
        if role is not None:
            conditions.append(col(SqlModelUser.role) == role)
        return conditions

    def get_users(
        self,
        page: int,
        limit: int,
        *,
        search: str | None = None,
        status: UserStatus | None = None,
        role: Role | None = None,
    ) -> list[User]:
        if page < 1 or limit < 1:
            raise ValueError("page and limit must be greater than zero")

        statement = (
            select(SqlModelUser)
            .where(*self._filters(search, status, role))
            .order_by(col(SqlModelUser.created_at), col(SqlModelUser.id))
            .offset((page - 1) * limit)
            .limit(limit)
        )
        return [
            SqlModelUserMapper.to_domain(user) for user in self.session.exec(statement)
        ]

    def count_users(
        self,
        *,
        search: str | None = None,
        status: UserStatus | None = None,
        role: Role | None = None,
    ) -> int:
        statement = (
            select(func.count())
            .select_from(SqlModelUser)
            .where(*self._filters(search, status, role))
        )
        return self.session.exec(statement).one()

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

    def get_user_by_id(self, user_id: str) -> User | None:
        record = self.session.get(
            SqlModelUser, SqlModelUserMapper.to_persistence_id(user_id)
        )
        return SqlModelUserMapper.to_domain(record) if record is not None else None

    def get_user_by_email(self, email: str) -> User | None:
        record = self.session.exec(
            select(SqlModelUser).where(func.lower(SqlModelUser.email) == email.lower())
        ).first()
        return SqlModelUserMapper.to_domain(record) if record is not None else None

    def replace_password(self, user_id: str, expected_hash: str, new_hash: str) -> bool:
        return self._set_password(user_id, expected_hash, new_hash, active_only=True)

    def reset_password(self, user_id: str, expected_hash: str, new_hash: str) -> bool:
        return self._set_password(user_id, expected_hash, new_hash, active_only=False)

    def _set_password(
        self, user_id: str, expected_hash: str, new_hash: str, *, active_only: bool
    ) -> bool:
        statement = update(SqlModelUser).where(
            col(SqlModelUser.id) == SqlModelUserMapper.to_persistence_id(user_id),
            col(SqlModelUser.password_hash) == expected_hash,
        )
        if active_only:
            statement = statement.where(col(SqlModelUser.status) == UserStatus.ACTIVE)
        statement = statement.values(password_hash=new_hash).returning(
            col(SqlModelUser.id)
        )
        try:
            changed = self.session.exec(statement).scalar_one_or_none() is not None
            self.session.commit()
            return changed
        except SQLAlchemyError:
            self.session.rollback()
            raise

    def update_user(self, user: User) -> User:
        record = self._get_record(user.id)
        updated = SqlModelUserMapper.to_model(user)
        for field in (
            "role",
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
