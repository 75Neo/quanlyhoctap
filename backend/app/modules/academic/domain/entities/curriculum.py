from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.domain.entities.errors import CurriculumRuleViolation
from app.modules.academic.domain.types import CurriculumStatus


@dataclass
class Curriculum:
    id: str
    code: str
    name: str
    version_no: int
    total_credits: int
    status: CurriculumStatus
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        self.code = self.code.strip()
        self.name = self.name.strip()

    def validate(self) -> Result[Curriculum, CurriculumRuleViolation]:
        if not 1 <= len(self.code) <= 30:
            return Failure(
                CurriculumRuleViolation(
                    "Curriculum code must contain 1 to 30 characters"
                )
            )
        if not 1 <= len(self.name) <= 150:
            return Failure(
                CurriculumRuleViolation(
                    "Curriculum name must contain 1 to 150 characters"
                )
            )
        if not 1 <= self.version_no <= 32767:
            return Failure(CurriculumRuleViolation("Invalid curriculum version"))
        if not 0 <= self.total_credits <= 32767:
            return Failure(
                CurriculumRuleViolation("Curriculum credits exceed the allowed range")
            )
        return Success(self)

    def ensure_draft(self) -> Result[None, CurriculumRuleViolation]:
        if self.status is not CurriculumStatus.DRAFT:
            return Failure(
                CurriculumRuleViolation("Only draft curriculums can be modified")
            )
        return Success(None)

    def revise(
        self,
        *,
        code: str | None = None,
        name: str | None = None,
        status: CurriculumStatus | None = None,
        total_credits: int | None = None,
        courses_changed: bool = False,
    ) -> Result[Curriculum, CurriculumRuleViolation]:
        if (
            code is not None
            or name is not None
            or total_credits is not None
            or courses_changed
        ):
            draft = self.ensure_draft()
            if not is_successful(draft):
                return draft.map(lambda _: self)
        if status is not None and status is not self.status:
            allowed = {
                CurriculumStatus.DRAFT: CurriculumStatus.ACTIVE,
                CurriculumStatus.ACTIVE: CurriculumStatus.ARCHIVED,
            }
            if allowed.get(self.status) is not status:
                return Failure(
                    CurriculumRuleViolation("Invalid curriculum status transition")
                )
            effective_credits = (
                self.total_credits if total_credits is None else total_credits
            )
            if status is CurriculumStatus.ACTIVE and not effective_credits:
                return Failure(
                    CurriculumRuleViolation("Cannot activate an empty curriculum")
                )
        return replace(
            self,
            code=self.code if code is None else code,
            name=self.name if name is None else name,
            status=self.status if status is None else status,
            total_credits=self.total_credits
            if total_credits is None
            else total_credits,
            version_no=self.version_no + 1,
            updated_at=datetime.now(UTC),
        ).validate()
