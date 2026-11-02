"""Curriculum completion and per-course status for the student."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.student_portal.application.errors import (
    PortalError,
    PortalNotFound,
)
from app.modules.student_portal.application.policies import (
    published_results,
)
from app.modules.student_portal.application.ports import StudentPortalReader


@dataclass(frozen=True, slots=True)
class GetLearningProgress:
    student_id: str


class GetLearningProgressHandler:
    def __init__(self, reader: StudentPortalReader) -> None:
        self.reader = reader

    def handle(
        self, query: GetLearningProgress
    ) -> Result[tuple[dict, list[dict]], PortalError]:
        try:
            curriculum, courses = self.reader.curriculum(query.student_id)
        except LookupError as error:
            return Failure(PortalNotFound(str(error)))
        passed = {
            row["course_id"]
            for row in published_results(self.reader, query.student_id)
            if row["result"] == "PASS"
        }
        details = [
            {**course, "completed": course["course_id"] in passed} for course in courses
        ]
        required = sum(c["credits"] for c in details if c["is_required"])
        required_done = sum(
            c["credits"] for c in details if c["is_required"] and c["completed"]
        )
        target = curriculum["total_credits"]
        elective_done = sum(
            c["credits"] for c in details if not c["is_required"] and c["completed"]
        )
        # The existing curriculum stores only a total credit target, without
        # elective-group quotas. Extra electives must not hide missing core courses.
        elective_quota = max(0, target - required)
        earned = min(target, required_done + min(elective_done, elective_quota))
        summary = {
            **curriculum,
            "earned_credits": earned,
            "remaining_credits": max(0, target - earned),
            "completion_percentage": round(100 * earned / target, 2) if target else 0,
            "required_credits": required,
            "required_completed_credits": required_done,
            "elective_completed_credits": min(elective_done, elective_quota),
        }
        return Success((summary, details))
