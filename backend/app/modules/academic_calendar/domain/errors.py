from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CalendarRuleViolation:
    """A calendar entity or operation violates a domain rule."""

    message: str

    def __str__(self) -> str:
        return self.message
