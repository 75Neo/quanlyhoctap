"""Redis-backed opaque sessions using redis-py transactions."""

from redis import Redis
from redis.exceptions import RedisError, WatchError
from returns.result import Failure, Result, Success

from app.core.sessions import AuthenticationUnavailable, AuthSession


class RedisSessionStore:
    def __init__(self, client: Redis) -> None:
        self.client = client

    def get_version(self, user_id: str) -> Result[int, AuthenticationUnavailable]:
        try:
            value = self.client.get(f"auth:user:{user_id}:version")
            return Success(int(value) if value is not None else 0)
        except RedisError:
            return Failure(AuthenticationUnavailable())

    def create(
        self, token_hash: str, session: AuthSession, ttl_seconds: int
    ) -> Result[bool, AuthenticationUnavailable]:
        session_key = f"auth:session:{token_hash}"
        index_key = f"auth:user:{session.user_id}:sessions"
        version_key = f"auth:user:{session.user_id}:version"
        try:
            with self.client.pipeline() as pipe:
                while True:
                    try:
                        pipe.watch(version_key)
                        version = int(pipe.get(version_key) or 0)
                        if version != session.version:
                            return Success(False)
                        now = self.client.time()[0]
                        pipe.multi()
                        pipe.hset(
                            session_key,
                            mapping={
                                "user_id": session.user_id,
                                "credential_fingerprint": session.credential_fingerprint,
                                "version": session.version,
                                "created_at": now,
                            },
                        )
                        pipe.expire(session_key, ttl_seconds)
                        pipe.zremrangebyscore(index_key, "-inf", now)
                        pipe.zadd(index_key, {token_hash: now + ttl_seconds})
                        pipe.expire(index_key, ttl_seconds, nx=True)
                        pipe.expire(index_key, ttl_seconds, gt=True)
                        pipe.execute()
                        return Success(True)
                    except WatchError:
                        continue
        except RedisError:
            return Failure(AuthenticationUnavailable())

    def get(
        self, token_hash: str
    ) -> Result[AuthSession | None, AuthenticationUnavailable]:
        try:
            data = self.client.hgetall(f"auth:session:{token_hash}")
            if not data or int(data["version"]) != int(
                self.client.get(f"auth:user:{data['user_id']}:version") or 0
            ):
                return Success(None)
            return Success(
                AuthSession(
                    str(data["user_id"]),
                    str(data["credential_fingerprint"]),
                    int(data["version"]),
                )
            )
        except RedisError:
            return Failure(AuthenticationUnavailable())

    def delete(
        self, token_hash: str, user_id: str
    ) -> Result[None, AuthenticationUnavailable]:
        try:
            with self.client.pipeline() as pipe:
                pipe.delete(f"auth:session:{token_hash}")
                pipe.zrem(f"auth:user:{user_id}:sessions", token_hash)
                pipe.execute()
            return Success(None)
        except RedisError:
            return Failure(AuthenticationUnavailable())

    def revoke_all(self, user_id: str) -> Result[None, AuthenticationUnavailable]:
        index_key = f"auth:user:{user_id}:sessions"
        try:
            with self.client.pipeline() as pipe:
                while True:
                    try:
                        pipe.watch(index_key)
                        tokens = pipe.zrange(index_key, 0, -1)
                        pipe.multi()
                        pipe.incr(f"auth:user:{user_id}:version")
                        if tokens:
                            pipe.delete(*(f"auth:session:{token}" for token in tokens))
                        pipe.delete(index_key)
                        pipe.execute()
                        return Success(None)
                    except WatchError:
                        continue
        except RedisError:
            return Failure(AuthenticationUnavailable())
