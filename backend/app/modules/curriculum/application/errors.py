from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CurriculumCodeAlreadyExists:
    pass


type CurriculumError = CurriculumCodeAlreadyExists
