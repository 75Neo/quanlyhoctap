from typing import NoReturn

from fastapi import HTTPException
from returns.pipeline import is_successful
from returns.result import Result

from app.modules.academic.application.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)


def unwrap_result[T, E: CourseError](result: Result[T, E]) -> T:
    if is_successful(result):
        return result.unwrap()
    return _raise_http_error(result.failure())


def _raise_http_error(error: CourseError) -> NoReturn:
    match error:
        case CourseNotFound(resource=resource):
            raise HTTPException(status_code=404, detail=f"{resource} not found")
        case CourseConflict(message=message):
            raise HTTPException(status_code=409, detail=message)
