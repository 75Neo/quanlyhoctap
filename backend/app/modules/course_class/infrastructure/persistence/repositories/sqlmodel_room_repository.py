from uuid import UUID

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.course_class.domain.entities.room import Room
from app.modules.course_class.domain.repositories.room_repository import RoomRepository
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_room_mapper import (
    SqlModelRoomMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_room import (
    SqlModelRoom,
)
from app.shared.resource_errors import StorageConflict


class SqlModelRoomRepository(RoomRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, id: str) -> Room | None:
        row = self.session.get(SqlModelRoom, UUID(id))
        return SqlModelRoomMapper.to_domain(row) if row is not None else None

    def list_page(self, page: int, limit: int) -> list[Room]:
        statement = select(SqlModelRoom)
        statement = statement.order_by(col(SqlModelRoom.id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelRoomMapper.to_domain(row) for row in self.session.exec(statement)
        ]

    def count(self) -> int:
        return self.session.exec(select(func.count()).select_from(SqlModelRoom)).one()

    def add(self, entity: Room) -> Room:
        row = SqlModelRoomMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelRoomMapper.to_domain(row)

    def update(self, entity: Room) -> Room:
        source = SqlModelRoomMapper.to_model(entity)
        row = self.session.get(SqlModelRoom, source.id)
        if row is None:
            raise LookupError("Room disappeared during update")
        for field in type(source).model_fields:
            if field not in ("id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelRoomMapper.to_domain(row)

    def remove(self, entity: Room) -> None:
        source = SqlModelRoomMapper.to_model(entity)
        row = self.session.get(SqlModelRoom, source.id)
        if row is None:
            raise LookupError("Room disappeared during deletion")
        self.session.delete(row)
        self._commit()

    def _commit(self) -> None:
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise StorageConflict() from error
        except SQLAlchemyError:
            self.session.rollback()
            raise
