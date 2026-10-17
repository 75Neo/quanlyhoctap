from typing import NoReturn

from fastapi import HTTPException

from app.modules.curriculum.application.errors import CurriculumError
from app.shared.result import Result


def unwrap_result[T, E: CurriculumError](result: Result[T, E]) -> T:
    return result.match(ok=lambda value: value, err=_raise_http_error)


def _raise_http_error(error: CurriculumError) -> NoReturn:
    raise HTTPException(status_code=409, detail="Curriculum code already exists")
