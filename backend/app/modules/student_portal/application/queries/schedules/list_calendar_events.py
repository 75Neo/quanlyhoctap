"""Class sessions or exams of the actor within a date window."""

from dataclasses import dataclass
from datetime import date

from app.modules.student_portal.application.ports import StudentPortalReader


@dataclass(frozen=True, slots=True)
class ListCalendarEvents:
    actor_id: str
    teaching: bool
    start: date
    end: date
    exams: bool


class ListCalendarEventsHandler:
    def __init__(self, reader: StudentPortalReader) -> None:
        self.reader = reader

    def handle(self, query: ListCalendarEvents) -> list[dict]:
        return self.reader.events(
            query.actor_id, query.teaching, query.start, query.end, query.exams
        )
