"""Get a grade within the authenticated lecturer's teaching assignments."""

from collections.abc import Callable

from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.repositories.grade_repository import GradeRepository
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetGradeUseCase:
    def __init__(
        self,
        repository: GradeRepository,
        lecturer_can_read: Callable[[str, str], bool],
    ) -> None:
        self.repository = repository
        self.lecturer_can_read = lecturer_can_read

    def execute(
        self, key: tuple[str, ...], lecturer_id: str | None = None
    ) -> Result[Grade, ResourceError]:
        entity = self.repository.get_by_enrollment_id_and_grade_component_id(
            key[0], key[1]
        )
        if (
            entity is not None
            and lecturer_id is not None
            and not self.lecturer_can_read(entity.enrollment_id, lecturer_id)
        ):
            return Err(ResourceNotFound("Grade"))
        return Ok(entity) if entity is not None else Err(ResourceNotFound("Grade"))
