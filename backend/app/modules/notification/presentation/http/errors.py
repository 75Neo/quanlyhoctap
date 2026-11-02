"""Translate notification failures into HTTP errors at the boundary."""

from typing import NoReturn

from fastapi import HTTPException
from returns.pipeline import is_successful
from returns.result import Result

from app.modules.notification.application.errors import (
    NotificationConflict,
    NotificationError,
    NotificationForbidden,
    NotificationInvalid,
    NotificationNotFound,
)


def unwrap_result[T, E: NotificationError](result: Result[T, E]) -> T:
    if is_successful(result):
        return result.unwrap()
    return _raise_http_error(result.failure())


def _raise_http_error(error: NotificationError) -> NoReturn:
    match error:
        case NotificationNotFound(message=message):
            raise HTTPException(status_code=404, detail=message)
        case NotificationForbidden(message=message):
            raise HTTPException(status_code=403, detail=message)
        case NotificationConflict(message=message):
            raise HTTPException(status_code=409, detail=message)
        case NotificationInvalid(message=message):
            raise HTTPException(status_code=422, detail=message)
