from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CreateCurriculumRequest:
    code: str
    name: str
