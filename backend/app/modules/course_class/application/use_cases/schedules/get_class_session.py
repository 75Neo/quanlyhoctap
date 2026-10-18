"""Simple operations for class session."""

from app.modules.course_class.domain.entities.class_session import ClassSession
from app.modules.course_class.domain.repositories.class_session_repository import (
    ClassSessionRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetClassSessionUseCase:
    def __init__(self, repository: ClassSessionRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[ClassSession, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        return (
            Ok(entity) if entity is not None else Err(ResourceNotFound("Class Session"))
        )
