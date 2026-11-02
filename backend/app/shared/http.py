from typing import NoReturn

from fastapi import HTTPException
from returns.pipeline import is_successful
from returns.result import Result

from app.shared.errors import ResourceConflict, ResourceError, ResourceNotFound


def unwrap_resource[T, E: ResourceError](result: Result[T, E]) -> T:
    if is_successful(result):
        return result.unwrap()
    return _raise_resource_error(result.failure())


def _raise_resource_error(error: ResourceError) -> NoReturn:
    match error:
        case ResourceNotFound(resource=resource):
            raise HTTPException(404, detail=f"{resource} not found")
        case ResourceConflict(message=message):
            raise HTTPException(409, detail=message)
