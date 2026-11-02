"""Student portal failures returned through Result."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PortalNotFound:
    message: str


@dataclass(frozen=True, slots=True)
class PortalForbidden:
    message: str


type PortalError = PortalNotFound | PortalForbidden
