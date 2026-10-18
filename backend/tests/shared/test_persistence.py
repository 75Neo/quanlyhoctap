import pytest
from app.shared.persistence import from_persisted
from app.shared.result import Err, Ok


def test_valid_persisted_entity_is_returned() -> None:
    value = object()

    assert from_persisted(Ok(value)) is value


def test_invalid_persisted_entity_raises_at_infrastructure_boundary() -> None:
    with pytest.raises(
        RuntimeError, match="Persisted entity violates domain rules: invalid code"
    ):
        from_persisted(Err("invalid code"))
