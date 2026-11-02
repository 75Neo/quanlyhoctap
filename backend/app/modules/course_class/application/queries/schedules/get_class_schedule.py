"""Simple operations for class schedule."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.repositories.class_schedule_repository import (
    ClassScheduleRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetClassSchedule:
    key: tuple[str, ...]


class GetClassScheduleHandler:
    def __init__(self, repository: ClassScheduleRepository) -> None:
        self.repository = repository

    def handle(self, query: GetClassSchedule) -> Result[ClassSchedule, ResourceError]:
        entity = self.repository.get_by_id(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Class Schedule"))
        )
