from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CourseRuleViolation:
    """A course violates a domain invariant."""

    message: str

    def __str__(self) -> str:
        return self.message
