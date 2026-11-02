from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime

from returns.result import Failure, Result, Success

from app.modules.academic.domain.entities.errors import CourseRuleViolation
from app.modules.academic.domain.types import CourseStatus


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

    def validate(self) -> Result[Course, CourseRuleViolation]:
        if not self.code or len(self.code) > 20:
            return Failure(
                CourseRuleViolation("Course code must contain 1 to 20 characters")
            )
        if not self.name or len(self.name) > 150:
            return Failure(
                CourseRuleViolation("Course name must contain 1 to 150 characters")
            )
        if not 1 <= self.credits <= 32767:
            return Failure(CourseRuleViolation("Course credits must be positive"))
        return Success(self)

    def revise(
        self,
        *,
        code: str | None = None,
        name: str | None = None,
        credits: int | None = None,
        description: str | None = None,
        status: CourseStatus | None = None,
    ) -> Result[Course, CourseRuleViolation]:
        return replace(
            self,
            code=self.code if code is None else code,
            name=self.name if name is None else name,
            credits=self.credits if credits is None else credits,
            description=self.description if description is None else description,
            status=self.status if status is None else status,
            updated_at=datetime.now(UTC),
        ).validate()
