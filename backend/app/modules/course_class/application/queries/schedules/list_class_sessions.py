"""Simple operations for class session."""

from dataclasses import dataclass

from app.modules.course_class.domain.entities.class_session import ClassSession
from app.modules.course_class.domain.repositories.class_session_repository import (
    ClassSessionRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListClassSessions:
    page: int
    limit: int


class ListClassSessionsHandler:
    def __init__(self, repository: ClassSessionRepository) -> None:
        self.repository = repository

    def handle(self, query: ListClassSessions) -> Page[ClassSession]:
        return Page(
            items=self.repository.list_page(query.page, query.limit),
            total=self.repository.count(),
        )
