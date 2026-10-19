from typing import NoReturn

from fastapi import HTTPException

from app.modules.academic.application.use_cases.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.shared.result import Result


def unwrap_result[T, E: CalendarError](result: Result[T, E]) -> T:
    return result.match(ok=lambda value: value, err=_raise_http_error)


def _raise_http_error(error: CalendarError) -> NoReturn:
    match error:
        case CalendarNotFound(resource=resource):
            raise HTTPException(status_code=404, detail=f"{resource} not found")
        case CalendarConflict(message=message):
            raise HTTPException(status_code=409, detail=message)
