from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CalendarRuleViolation:
    """A calendar entity or operation violates a domain rule."""

    message: str

    def __str__(self) -> str:
        return self.message


@dataclass(frozen=True, slots=True)
class CourseRuleViolation:
    """A course violates a domain invariant."""

    message: str

    def __str__(self) -> str:
        return self.message


@dataclass(frozen=True, slots=True)
class CurriculumRuleViolation:
    """A curriculum or its course association violates a business rule."""

    message: str

    def __str__(self) -> str:
        return self.message
