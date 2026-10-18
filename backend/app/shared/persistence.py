from typing import Never

from app.shared.result import Result


def _reject_persisted(error: object) -> Never:
    raise RuntimeError(f"Persisted entity violates domain rules: {error}")


def from_persisted[T, E](result: Result[T, E]) -> T:
    """Reject corrupt persisted records at the infrastructure boundary."""
    return result.match(ok=lambda value: value, err=_reject_persisted)
