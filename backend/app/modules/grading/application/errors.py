"""Grade import failures returned through Result and mapped to HTTP at the edge."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GradeImportRejected:
    """Row-level problems, reported back to the lecturer."""

    errors: list[dict]


@dataclass(frozen=True, slots=True)
class GradeImportNotFound:
    message: str


@dataclass(frozen=True, slots=True)
class GradeImportForbidden:
    message: str


@dataclass(frozen=True, slots=True)
class GradeImportStoreUnavailable:
    message: str


type GradeImportError = (
    GradeImportRejected
    | GradeImportNotFound
    | GradeImportForbidden
    | GradeImportStoreUnavailable
)
