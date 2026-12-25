import pytest
from returns.result import Failure, Success

from app.shared.persistence import from_persisted


def test_valid_persisted_entity_is_returned() -> None:
    value = object()

    assert from_persisted(Success(value)) is value


def test_invalid_persisted_entity_raises_at_infrastructure_boundary() -> None:
    with pytest.raises(
        RuntimeError, match="Persisted entity violates domain rules: invalid code"
    ):
        from_persisted(Failure("invalid code"))
