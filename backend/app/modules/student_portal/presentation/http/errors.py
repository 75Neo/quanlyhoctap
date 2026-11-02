"""Translate student portal failures into HTTP errors at the boundary."""

from typing import NoReturn

from fastapi import HTTPException
from returns.pipeline import is_successful
from returns.result import Result

from app.modules.student_portal.application.errors import (
    PortalError,
    PortalForbidden,
    PortalNotFound,
)


def unwrap_result[T, E: PortalError](result: Result[T, E]) -> T:
    if is_successful(result):
        return result.unwrap()
    return _raise_http_error(result.failure())


def _raise_http_error(error: PortalError) -> NoReturn:
    match error:
        case PortalNotFound(message=message):
            raise HTTPException(status_code=404, detail=message)
        case PortalForbidden(message=message):
            raise HTTPException(status_code=403, detail=message)
