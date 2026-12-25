"""Opt-in Redis smoke test for the configured backend connection."""

import os

import pytest

from app.core.config import app_config
from app.core.redis import create_redis_client


@pytest.mark.skipif(
    os.getenv("RUN_BACKEND_INTEGRATION") != "1",
    reason="Set RUN_BACKEND_INTEGRATION=1 to test local Redis",
)
def test_redis_ping():
    client = create_redis_client(str(app_config.redis_url))
    try:
        assert client.ping()
    finally:
        client.close()
