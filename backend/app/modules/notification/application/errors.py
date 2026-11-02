"""Notification failures returned through Result and mapped to HTTP at the edge."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NotificationNotFound:
    message: str = "Notification not found"


@dataclass(frozen=True, slots=True)
class NotificationForbidden:
    message: str


@dataclass(frozen=True, slots=True)
class NotificationConflict:
    message: str


@dataclass(frozen=True, slots=True)
class NotificationInvalid:
    message: str


type NotificationError = (
    NotificationNotFound
    | NotificationForbidden
    | NotificationConflict
    | NotificationInvalid
)


class NotificationRejected(Exception):
    """Raised by adapters when a rule fails under a row lock; handlers return it."""

    def __init__(self, error: NotificationError) -> None:
        super().__init__(error.message)
        self.error = error
