from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CurriculumCodeAlreadyExists:
    pass


@dataclass(frozen=True, slots=True)
class CurriculumNotFound:
    resource: str = "Curriculum"


@dataclass(frozen=True, slots=True)
class CurriculumConflict:
    message: str


type CurriculumError = (
    CurriculumCodeAlreadyExists | CurriculumNotFound | CurriculumConflict
)
