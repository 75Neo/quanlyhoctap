"""Password hashing helpers backed by Argon2id."""

from argon2 import PasswordHasher, Type
from argon2.exceptions import HashingError, InvalidHashError, VerificationError
from returns.result import Failure, Result, Success

_password_hasher = PasswordHasher(type=Type.ID)


def hash_password(password: str) -> Result[str, HashingError]:
    """Hash a password with a fresh, securely generated salt."""
    try:
        return Success(_password_hasher.hash(password))
    except HashingError as error:
        return Failure(error)


def verify_password(
    password: str, password_hash: str
) -> Result[bool, VerificationError | InvalidHashError]:
    """Return Success(True) on a match, or Failure for mismatches and invalid hashes."""
    try:
        return Success(_password_hasher.verify(password_hash, password))
    except (VerificationError, InvalidHashError) as error:
        return Failure(error)


def needs_rehash(password_hash: str) -> Result[bool, InvalidHashError]:
    """Check a verified hash against current parameters, or Failure if invalid."""
    try:
        return Success(_password_hasher.check_needs_rehash(password_hash))
    except InvalidHashError as error:
        return Failure(error)
