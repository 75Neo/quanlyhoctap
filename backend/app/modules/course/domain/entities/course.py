from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime

from app.modules.course.domain.enums import CourseStatus
from app.modules.course.domain.errors import CourseRuleViolation


@dataclass
class Course:
    id: str
    code: str
    name: str
    credits: int
    description: str
    status: CourseStatus
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        self.code = self.code.strip()
        self.name = self.name.strip()
        if not self.code or len(self.code) > 20:
            raise CourseRuleViolation("Course code must contain 1 to 20 characters")
        if not self.name or len(self.name) > 150:
            raise CourseRuleViolation("Course name must contain 1 to 150 characters")
        if not 1 <= self.credits <= 32767:
            raise CourseRuleViolation("Course credits must be positive")

    def revise(
        self,
        *,
        code: str | None = None,
        name: str | None = None,
        credits: int | None = None,
        description: str | None = None,
        status: CourseStatus | None = None,
    ) -> Course:
        return replace(
            self,
            code=self.code if code is None else code,
            name=self.name if name is None else name,
            credits=self.credits if credits is None else credits,
            description=self.description if description is None else description,
            status=self.status if status is None else status,
            updated_at=datetime.now(UTC),
        )
