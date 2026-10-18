"""Simple operations for class session."""

from app.modules.schedule.domain.entities.class_session import ClassSession
from app.modules.schedule.domain.repositories.class_session_repository import (
    ClassSessionRepository,
)


class ListClassSessionsUseCase:
    def __init__(self, repository: ClassSessionRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[ClassSession], int]:
        return self.repository.list_page(page, limit), self.repository.count()
