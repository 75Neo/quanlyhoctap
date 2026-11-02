"""Simple operations for class session."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.class_session import ClassSession
from app.modules.course_class.domain.repositories.class_session_repository import (
    ClassSessionRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetClassSession:
    key: tuple[str, ...]


class GetClassSessionHandler:
    def __init__(self, repository: ClassSessionRepository) -> None:
        self.repository = repository

    def handle(self, query: GetClassSession) -> Result[ClassSession, ResourceError]:
        entity = self.repository.get_by_id(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Class Session"))
        )
