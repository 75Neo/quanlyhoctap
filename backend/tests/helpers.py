"""Test helpers for reading results through the Result API."""

from typing import NoReturn, Protocol, cast

import pytest
from returns.pipeline import is_successful
from returns.result import Result


def expect_ok[T, E](result: Result[T, E]) -> T:
    assert is_successful(result), f"expected Success, got {result!r}"
    return result.unwrap()


def expect_err[T, E](result: Result[T, E]) -> E:
    assert not is_successful(result), f"expected Failure, got {result!r}"
    return result.failure()


def _unreachable(value: object) -> NoReturn:
    pytest.fail(f"unexpected branch reached: {value!r}")


class Conflict(Protocol):
    @property
    def message(self) -> str: ...


def expect_conflict[T, E](result: Result[T, E]) -> Conflict:
    """Read a failure that carries a human-readable conflict message."""
    error = expect_err(result)
    assert isinstance(getattr(error, "message", None), str), (
        f"expected a conflict, got {error!r}"
    )
    return cast(Conflict, error)
