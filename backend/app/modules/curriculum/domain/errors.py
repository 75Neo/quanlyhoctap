from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CurriculumRuleViolation:
    """A curriculum or its course association violates a business rule."""

    message: str

    def __str__(self) -> str:
        return self.message
