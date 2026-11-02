"""Simple operations for course class."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetCourseClass:
    key: tuple[str, ...]


class GetCourseClassHandler:
    def __init__(self, repository: CourseClassRepository) -> None:
        self.repository = repository

    def handle(self, query: GetCourseClass) -> Result[CourseClass, ResourceError]:
        entity = self.repository.get_by_id(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Course Class"))
        )
