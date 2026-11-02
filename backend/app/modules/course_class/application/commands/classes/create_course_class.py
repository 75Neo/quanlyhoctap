"""Simple operations for course class."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.modules.course_class.domain.types import GradingStatus
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class CreateCourseClass:
    data: Mapping[str, Any]


class CreateCourseClassHandler:
    def __init__(
        self,
        repository: CourseClassRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(self, command: CreateCourseClass) -> Result[CourseClass, ResourceError]:
        schedule_inputs = command.data.get("schedules", [])
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
            if key != "schedules"
        }
        values["id"] = str(uuid4())
        values.update(
            grading_status=GradingStatus.DRAFT, finalized_by=None, finalized_at=None
        )
        now = datetime.now(UTC)
        values.update(created_at=now, updated_at=now)
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Failure(ResourceConflict(error))
        if schedule_inputs:
            schedules = [
                ClassSchedule(
                    id=str(uuid4()),
                    course_class_id=values["id"],
                    room_id=str(schedule["room_id"]),
                    day_of_week=int(schedule["day_of_week"]),
                    start_period_no=int(schedule["start_period_no"]),
                    end_period_no=int(schedule["end_period_no"]),
                    start_date=schedule["start_date"],
                    end_date=schedule["end_date"],
                )
                for schedule in schedule_inputs
            ]
            return self._write(
                lambda: self.repository.add_with_schedules(
                    CourseClass(**values), schedules
                )
            )
        return self._write(lambda: self.repository.add(CourseClass(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Course Class conflicts with existing data")
            )
        except ValueError as error:
            return Failure(ResourceConflict(str(error)))
