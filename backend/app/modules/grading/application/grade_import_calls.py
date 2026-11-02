"""Turns the gateway's exceptions into Result failures for the import handlers."""

from collections.abc import Callable

from returns.result import Failure, Result, Success

from app.modules.grading.application.errors import (
    GradeImportError,
    GradeImportForbidden,
    GradeImportNotFound,
    GradeImportRejected,
    GradeImportStoreUnavailable,
)
from app.modules.grading.application.grade_import import (
    GradeImportInvalid,
    GradeImportUnavailable,
)


def capture_import_failures[T](call: Callable[[], T]) -> Result[T, GradeImportError]:
    try:
        return Success(call())
    except GradeImportInvalid as error:
        return Failure(GradeImportRejected(error.errors))
    except LookupError as error:
        return Failure(GradeImportNotFound(str(error)))
    except PermissionError as error:
        return Failure(GradeImportForbidden(str(error)))
    except GradeImportUnavailable as error:
        return Failure(GradeImportStoreUnavailable(str(error)))
