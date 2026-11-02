from typing import NoReturn

from fastapi import HTTPException
from returns.pipeline import is_successful
from returns.result import Result

from app.modules.academic.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)


def unwrap_result[T, E: CalendarError](result: Result[T, E]) -> T:
    if is_successful(result):
        return result.unwrap()
    return _raise_http_error(result.failure())


def _raise_http_error(error: CalendarError) -> NoReturn:
    match error:
        case CalendarNotFound(resource=resource):
            raise HTTPException(status_code=404, detail=f"{resource} not found")
        case CalendarConflict(message=message):
            raise HTTPException(status_code=409, detail=message)
