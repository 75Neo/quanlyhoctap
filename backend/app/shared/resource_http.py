from typing import NoReturn

from fastapi import HTTPException

from app.shared.resource_errors import ResourceConflict, ResourceError, ResourceNotFound
from app.shared.result import Result


def unwrap_resource[T, E: ResourceError](result: Result[T, E]) -> T:
    return result.match(ok=lambda value: value, err=_raise_resource_error)


def _raise_resource_error(error: ResourceError) -> NoReturn:
    match error:
        case ResourceNotFound(resource=resource):
            raise HTTPException(404, detail=f"{resource} not found")
        case ResourceConflict(message=message):
            raise HTTPException(409, detail=message)
