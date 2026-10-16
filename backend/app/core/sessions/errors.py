"""Session failure values returned through Result."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class InvalidSession:
    pass


@dataclass(frozen=True, slots=True)
class AuthenticationUnavailable:
    pass
