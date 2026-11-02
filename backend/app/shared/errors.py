from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ResourceNotFound:
    resource: str


@dataclass(frozen=True, slots=True)
class ResourceConflict:
    message: str


type ResourceError = ResourceNotFound | ResourceConflict


class StorageConflict(Exception):
    """Repository already rolled back a constraint failure."""
