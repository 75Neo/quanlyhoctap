import pytest
from app.shared.result import Err, Ok


def test_ok_transforms_success_and_skips_error_callbacks() -> None:
    result = Ok(2).map(lambda value: value + 1).and_then(lambda value: Ok(value * 2))

    assert result == Ok(6)
    assert result.is_ok() and not result.is_err()
    assert result.map_error(lambda _: pytest.fail("unexpected error callback")) == Ok(6)
    assert result.recover(lambda _: pytest.fail("unexpected recovery")) == Ok(6)
    assert (
        result.match(
            ok=lambda value: value,
            err=lambda _: pytest.fail("unexpected error match"),
        )
        == 6
    )
    assert result.unwrap_or(0) == 6


def test_err_transforms_error_and_skips_success_callbacks() -> None:
    result = Err("bad").map(lambda _: pytest.fail("unexpected success callback"))
    result = result.and_then(lambda _: pytest.fail("unexpected continuation"))

    assert result == Err("bad")
    assert result.is_err() and not result.is_ok()
    assert result.map_error(str.upper) == Err("BAD")
    assert (
        result.match(
            ok=lambda _: pytest.fail("unexpected success match"),
            err=lambda error: error,
        )
        == "bad"
    )
    assert result.unwrap_or(0) == 0
    assert result.recover(lambda error: Ok(len(error))) == Ok(3)


def test_callback_exceptions_propagate() -> None:
    def broken(_: int) -> int:
        raise ValueError("broken callback")

    with pytest.raises(ValueError, match="broken callback"):
        Ok(1).map(broken)
