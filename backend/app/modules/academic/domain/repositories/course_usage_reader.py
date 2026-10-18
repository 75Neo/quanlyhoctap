from typing import Protocol


class CourseUsageReader(Protocol):
    """Read course usage from other bounded contexts."""

    def uses_course(self, course_id: str) -> bool: ...
