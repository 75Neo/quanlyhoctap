from enum import Enum


# ACTIVE acts normally; LOCKED signs in read-only; DISABLED cannot sign in.
class UserStatus(str, Enum):
    ACTIVE = "ACTIVE"
    LOCKED = "LOCKED"
    DISABLED = "DISABLED"


SIGN_IN_STATUSES = frozenset({UserStatus.ACTIVE, UserStatus.LOCKED})
"""Statuses that may hold a session; only ACTIVE accounts may act."""
