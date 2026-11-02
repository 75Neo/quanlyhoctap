"""Translate grade import failures into HTTP errors at the boundary."""

from typing import NoReturn

from fastapi import HTTPException
from returns.pipeline import is_successful
from returns.result import Result

from app.modules.grading.application.errors import (
    GradeImportError,
    GradeImportForbidden,
    GradeImportNotFound,
    GradeImportRejected,
    GradeImportStoreUnavailable,
)


def unwrap_result[T, E: GradeImportError](result: Result[T, E]) -> T:
    if is_successful(result):
        return result.unwrap()
    return _raise_http_error(result.failure())


def _raise_http_error(error: GradeImportError) -> NoReturn:
    match error:
        case GradeImportRejected(errors=errors):
            raise HTTPException(status_code=422, detail=errors)
        case GradeImportNotFound(message=message):
            raise HTTPException(status_code=404, detail=message)
        case GradeImportForbidden(message=message):
            raise HTTPException(status_code=403, detail=message)
        case GradeImportStoreUnavailable(message=message):
            raise HTTPException(status_code=503, detail=message)
