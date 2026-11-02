"""Page of results returned by list queries; page numbers are 1-based."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Page[T]:
    items: list[T]
    total: int
