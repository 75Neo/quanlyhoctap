"""Simple operations for course class."""

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetCourseClassUseCase:
    def __init__(self, repository: CourseClassRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[CourseClass, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        return (
            Ok(entity) if entity is not None else Err(ResourceNotFound("Course Class"))
        )
