from typing import NoReturn

from fastapi import HTTPException
from returns.pipeline import is_successful
from returns.result import Result

from app.modules.academic.application.errors import (
    CurriculumCodeAlreadyExists,
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)


def unwrap_result[T, E: CurriculumError](result: Result[T, E]) -> T:
    if is_successful(result):
        return result.unwrap()
    return _raise_http_error(result.failure())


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
