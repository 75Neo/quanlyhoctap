"""Simple operations for class schedule."""

from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.repositories.class_schedule_repository import (
    ClassScheduleRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetClassScheduleUseCase:
    def __init__(self, repository: ClassScheduleRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[ClassSchedule, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        return (
            Ok(entity)
            if entity is not None
            else Err(ResourceNotFound("Class Schedule"))
        )
