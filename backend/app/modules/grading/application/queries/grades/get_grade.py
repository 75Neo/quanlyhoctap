"""Get a grade within the authenticated lecturer's teaching assignments."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.repositories.grade_repository import GradeRepository
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetGrade:
    key: tuple[str, ...]
    lecturer_id: str | None = None


class GetGradeHandler:
    def __init__(
        self,
        repository: GradeRepository,
        lecturer_can_read: Callable[[str, str], bool],
    ) -> None:
        self.repository = repository
        self.lecturer_can_read = lecturer_can_read

    def handle(self, query: GetGrade) -> Result[Grade, ResourceError]:
        entity = self.repository.get_by_enrollment_id_and_grade_component_id(
            query.key[0], query.key[1]
        )
        if (
            entity is not None
            and query.lecturer_id is not None
            and not self.lecturer_can_read(entity.enrollment_id, query.lecturer_id)
        ):
            return Failure(ResourceNotFound("Grade"))
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Grade"))
        )
