from app.modules.course_class.domain.entities.room import Room
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_room import (
    SqlModelRoom,
)


class SqlModelRoomMapper:
    @staticmethod
    def to_model(entity: Room) -> SqlModelRoom:
        return SqlModelRoom.model_validate(
            {
                "id": entity.id,
                "code": entity.code,
                "building": entity.building,
                "capacity": entity.capacity,
                "status": entity.status,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelRoom) -> Room:
        return Room(
            id=str(record.id),
            code=record.code,
            building=record.building,
            capacity=record.capacity,
            status=record.status,
        )
