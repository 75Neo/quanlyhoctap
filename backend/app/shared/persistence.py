from typing import Never

from returns.pipeline import is_successful
from returns.result import Result


def _reject_persisted(error: object) -> Never:
    raise RuntimeError(f"Persisted entity violates domain rules: {error}")


def from_persisted[T, E](result: Result[T, E]) -> T:
    """Reject corrupt persisted records at the infrastructure boundary."""
    if is_successful(result):
        return result.unwrap()
    return _reject_persisted(result.failure())
