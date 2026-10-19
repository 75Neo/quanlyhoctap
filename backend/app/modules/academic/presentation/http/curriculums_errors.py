from typing import NoReturn

from fastapi import HTTPException

from app.modules.academic.application.use_cases.errors import (
    CurriculumCodeAlreadyExists,
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.shared.result import Result


def unwrap_result[T, E: CurriculumError](result: Result[T, E]) -> T:
    return result.match(ok=lambda value: value, err=_raise_http_error)


def _raise_http_error(error: CurriculumError) -> NoReturn:
    match error:
        case CurriculumNotFound(resource=resource):
            raise HTTPException(status_code=404, detail=f"{resource} not found")
        case CurriculumCodeAlreadyExists():
            raise HTTPException(
                status_code=409, detail="Curriculum code already exists"
            )
        case CurriculumConflict(message=message):
            raise HTTPException(status_code=409, detail=message)
