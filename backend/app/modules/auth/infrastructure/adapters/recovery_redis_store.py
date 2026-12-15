"""Redis recovery queue and one-time links (30-day audit retention)."""

import re
import secrets
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from uuid import uuid4

from redis import Redis
from redis.exceptions import RedisError, WatchError

from app.modules.auth.application.ports import (
    RecoveryStoreUnavailable,
    RecoveryTicket,
)

HISTORY_SECONDS = 30 * 86400
LINK_SECONDS = 2 * 3600
INDEX_KEY = "auth:recovery:requests"


def _now() -> datetime:
    return datetime.now(UTC)


def _parse(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


def _text(value: str | bytes) -> str:
    return value.decode("utf-8") if isinstance(value, bytes) else value


def _record(data: dict[str | bytes, str | bytes]) -> dict[str, str]:
    return {_text(key): _text(value) for key, value in data.items()}


def _ticket(data: dict[str, str]) -> RecoveryTicket:
    expires = _parse(data.get("expires_at"))
    status = data["status"]
    if status == "ISSUED" and expires is not None and expires <= _now():
        status = "EXPIRED"
    return RecoveryTicket(
        id=data["id"],
        user_id=data["user_id"],
        email=data["email"],
        created_at=datetime.fromisoformat(data["created_at"]),
        status=status,
        handled_by=data.get("handled_by"),
        handled_at=_parse(data.get("handled_at")),
        expires_at=expires,
        sent_by=data.get("sent_by"),
        sent_at=_parse(data.get("sent_at")),
        completed_at=_parse(data.get("completed_at")),
    )


def _request_key(request_id: str) -> str:
    return f"auth:recovery:request:{request_id}"


def _active_key(user_id: str) -> str:
    return f"auth:recovery:active:{user_id}"


class RedisRecoveryStore:
    def __init__(self, client: Redis):
        self.client = client

    def allow_request(self, email: str, client_ip: str) -> bool:
        # Hash PII in limiter keys. Ignore excess attempts without disclosing an account.
        digest = sha256(email.strip().lower().encode()).hexdigest()
        ip_digest = sha256(client_ip.encode()).hexdigest()
        try:
            ip_key = f"auth:recovery:ip:{ip_digest}"
            with self.client.pipeline() as pipe:
                pipe.incr(ip_key)
                pipe.expire(ip_key, 600, nx=True)
                count = int(pipe.execute()[0])
            if count > 20:
                return False
            return bool(
                self.client.set(
                    f"auth:recovery:throttle:{digest}", "1", nx=True, ex=300
                )
            )
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc

    def create(self, user_id: str, email: str) -> None:
        key = _active_key(user_id)
        now = _now()
        request_id = str(uuid4())
        try:
            with self.client.pipeline() as pipe:
                while True:
                    try:
                        pipe.watch(key)
                        existing_id = pipe.get(key)
                        if existing_id:
                            existing = pipe.hgetall(_request_key(_text(existing_id)))
                            if existing and _ticket(_record(existing)).status in (
                                "PENDING",
                                "ISSUED",
                            ):
                                return
                        pipe.multi()
                        pipe.hset(
                            _request_key(request_id),
                            mapping={
                                "id": request_id,
                                "user_id": user_id,
                                "email": email,
                                "created_at": now.isoformat(),
                                "status": "PENDING",
                            },
                        )
                        pipe.expire(_request_key(request_id), HISTORY_SECONDS)
                        pipe.set(key, request_id, ex=HISTORY_SECONDS)
                        pipe.zadd(INDEX_KEY, {request_id: now.timestamp()})
                        pipe.zremrangebyscore(
                            INDEX_KEY, "-inf", now.timestamp() - HISTORY_SECONDS
                        )
                        pipe.execute()
                        return
                    except WatchError:
                        continue
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc

    def list_page(
        self, page: int, limit: int, status: str | None, search: str | None = None
    ) -> tuple[list[RecoveryTicket], int]:
        try:
            self.client.zremrangebyscore(
                INDEX_KEY, "-inf", _now().timestamp() - HISTORY_SECONDS
            )
            ids = self.client.zrevrange(INDEX_KEY, 0, -1)
            with self.client.pipeline() as pipe:
                for request_id in ids:
                    if isinstance(request_id, (str, bytes)):
                        pipe.hgetall(_request_key(_text(request_id)))
                records = pipe.execute()
            tickets = [_ticket(_record(record)) for record in records if record]
            if status:
                tickets = [ticket for ticket in tickets if ticket.status == status]
            if search and (term := search.strip().casefold()):
                tickets = [
                    ticket for ticket in tickets if term in ticket.email.casefold()
                ]
            return tickets[(page - 1) * limit : page * limit], len(tickets)
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc

    def get(self, request_id: str) -> RecoveryTicket | None:
        try:
            record = self.client.hgetall(_request_key(request_id))
            return _ticket(_record(record)) if record else None
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc

    def issue(self, request_id: str, actor_id: str) -> str | None:
        key = _request_key(request_id)
        token = secrets.token_urlsafe(32)
        digest = sha256(token.encode()).hexdigest()
        now = _now()
        try:
            with self.client.pipeline() as pipe:
                while True:
                    try:
                        pipe.watch(key)
                        record = _record(pipe.hgetall(key))
                        if not record or record.get("status") != "PENDING":
                            return None
                        pipe.multi()
                        pipe.hset(
                            key,
                            mapping={
                                "status": "ISSUED",
                                "handled_by": actor_id,
                                "handled_at": now.isoformat(),
                                "expires_at": (
                                    now + timedelta(seconds=LINK_SECONDS)
                                ).isoformat(),
                            },
                        )
                        pipe.set(
                            f"auth:recovery:token:{digest}", request_id, ex=LINK_SECONDS
                        )
                        pipe.execute()
                        return token
                    except WatchError:
                        continue
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc

    def reject(self, request_id: str, actor_id: str) -> bool:
        key = _request_key(request_id)
        try:
            with self.client.pipeline() as pipe:
                while True:
                    try:
                        pipe.watch(key)
                        record = _record(pipe.hgetall(key))
                        if not record or record.get("status") != "PENDING":
                            return False
                        active = _active_key(record["user_id"])
                        pipe.watch(active)
                        current = pipe.get(active)
                        remove_active = (
                            current is not None and _text(current) == request_id
                        )
                        pipe.multi()
                        pipe.hset(
                            key,
                            mapping={
                                "status": "REJECTED",
                                "handled_by": actor_id,
                                "handled_at": _now().isoformat(),
                            },
                        )
                        if remove_active:
                            pipe.delete(active)
                        pipe.execute()
                        return True
                    except WatchError:
                        continue
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc

    def mark_sent(self, request_id: str, actor_id: str) -> bool:
        key = _request_key(request_id)
        try:
            with self.client.pipeline() as pipe:
                while True:
                    try:
                        pipe.watch(key)
                        record = _record(pipe.hgetall(key))
                        if (
                            not record
                            or _ticket(record).status != "ISSUED"
                            or "sent_at" in record
                        ):
                            return False
                        pipe.multi()
                        pipe.hset(
                            key,
                            mapping={
                                "sent_by": actor_id,
                                "sent_at": _now().isoformat(),
                            },
                        )
                        pipe.execute()
                        return True
                    except WatchError:
                        continue
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc

    def has_live_token(self, token: str) -> bool:
        if re.fullmatch(r"[A-Za-z0-9_-]{43}", token) is None:
            return False
        digest = sha256(token.encode()).hexdigest()
        try:
            request_id = self.client.get(f"auth:recovery:token:{digest}")
            if request_id is None:
                return False
            ticket = self.get(_text(request_id))
            return ticket is not None and ticket.status == "ISSUED"
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc

    def consume(self, token: str) -> RecoveryTicket | None:
        if re.fullmatch(r"[A-Za-z0-9_-]{43}", token) is None:
            return None
        digest = sha256(token.encode()).hexdigest()
        try:
            # GETDEL makes each link usable at most once, even for concurrent requests.
            request_id = self.client.getdel(f"auth:recovery:token:{digest}")
            if request_id is None:
                return None
            ticket = self.get(_text(request_id))
            return ticket if ticket and ticket.status == "ISSUED" else None
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc

    def complete(self, request_id: str) -> None:
        key = _request_key(request_id)
        try:
            with self.client.pipeline() as pipe:
                while True:
                    try:
                        pipe.watch(key)
                        record = _record(pipe.hgetall(key))
                        if not record:
                            return
                        active = _active_key(record["user_id"])
                        pipe.watch(active)
                        current = pipe.get(active)
                        remove_active = (
                            current is not None and _text(current) == request_id
                        )
                        pipe.multi()
                        pipe.hset(
                            key,
                            mapping={
                                "status": "COMPLETED",
                                "completed_at": _now().isoformat(),
                            },
                        )
                        if remove_active:
                            pipe.delete(active)
                        pipe.execute()
                        return
                    except WatchError:
                        continue
        except RedisError as exc:
            raise RecoveryStoreUnavailable() from exc
