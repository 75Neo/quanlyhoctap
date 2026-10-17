"""Test helpers for reading results through the Result API."""

from typing import NoReturn

import pytest
from app.shared.result import Result


def expect_ok[T, E](result: Result[T, E]) -> T:
    assert result.is_ok(), f"expected Ok, got {result!r}"
    return result.match(ok=lambda value: value, err=_unreachable)


def expect_err[T, E](result: Result[T, E]) -> E:
    assert result.is_err(), f"expected Err, got {result!r}"
    return result.match(ok=_unreachable, err=lambda error: error)


def _unreachable(value: object) -> NoReturn:
    pytest.fail(f"unexpected branch reached: {value!r}")
