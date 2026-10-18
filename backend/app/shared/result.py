from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Generic, Never, TypeVar

T_co = TypeVar("T_co", covariant=True)
E_co = TypeVar("E_co", covariant=True)


class _ResultMethods(Generic[T_co, E_co]):  # noqa: UP046
    __slots__ = ()

    def is_ok(self) -> bool:
        return self.match(ok=lambda _: True, err=lambda _: False)

    def is_err(self) -> bool:
        return self.match(ok=lambda _: False, err=lambda _: True)

    def map[U](self, transform: Callable[[T_co], U], /) -> Result[U, E_co]:
        return self.match(ok=lambda value: Ok(transform(value)), err=Err)

    def map_error[F](self, transform: Callable[[E_co], F], /) -> Result[T_co, F]:
        return self.match(ok=Ok, err=lambda error: Err(transform(error)))

    def and_then[U, F](
        self, next_result: Callable[[T_co], Result[U, F]], /
    ) -> Result[U, E_co | F]:
        return self.match(ok=next_result, err=Err)

    def recover[U, F](
        self, fallback: Callable[[E_co], Result[U, F]], /
    ) -> Result[T_co | U, F]:
        return self.match(ok=Ok, err=fallback)

    def unwrap_or[U](self, default: U, /) -> T_co | U:
        return self.match(ok=lambda value: value, err=lambda _: default)

    def match[R](self, *, ok: Callable[[T_co], R], err: Callable[[E_co], R]) -> R:
        raise NotImplementedError


@dataclass(frozen=True, slots=True)
class Ok(_ResultMethods[T_co, Never], Generic[T_co]):  # noqa: UP046
    value: T_co

    def match[R](self, *, ok: Callable[[T_co], R], err: Callable[[Never], R]) -> R:
        return ok(self.value)


@dataclass(frozen=True, slots=True)
class Err(_ResultMethods[Never, E_co], Generic[E_co]):  # noqa: UP046
    error: E_co

    def match[R](self, *, ok: Callable[[Never], R], err: Callable[[E_co], R]) -> R:
        return err(self.error)


type Result[T, E] = Ok[T] | Err[E]
