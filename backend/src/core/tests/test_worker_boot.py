"""Worker boot checks Redis with an isolated, short-lived cache client."""

# Built-in Dependencies
from unittest.mock import AsyncMock, Mock

# Third-Party Dependencies
import pytest

# Local Dependencies
from src import worker
from src.core.utils import cache
from src.core.utils.redis_options import MAINT_NOTIFICATIONS_DISABLED

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("failure_at", [None, "create", "ping", "negative_ping"])
def test_worker_ready_checks_redis_and_preserves_task_cache_lifecycle(
    monkeypatch, settings, failure_at
):
    client = AsyncMock()
    client.ping.return_value = failure_at != "negative_ping"
    factory = Mock(return_value=client)
    if failure_at == "create":
        factory.side_effect = ValueError("invalid connection settings")
    elif failure_at == "ping":
        client.ping.side_effect = ConnectionError("unavailable")
    logger = Mock()
    monkeypatch.setattr(worker, "logger_worker", logger)
    monkeypatch.setattr(cache.Redis, "from_url", factory)
    api_client, api_pool = cache.client, cache.pool

    worker.on_worker_ready(sender="test-worker")

    factory.assert_called_once_with(
        str(settings.REDIS_CACHE_URL),
        encoding="utf8",
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
        maint_notifications_config=MAINT_NOTIFICATIONS_DISABLED,
    )
    if failure_at != "create":
        client.ping.assert_awaited_once_with()
        client.aclose.assert_awaited_once_with()
    else:
        client.ping.assert_not_awaited()
        client.aclose.assert_not_awaited()
    if failure_at is None:
        logger.info.assert_any_call("Redis cache reachability confirmed at worker boot")
        logger.exception.assert_not_called()
    else:
        logger.exception.assert_called_once_with("Redis cache health-check failed at worker boot")
    logger.info.assert_any_call("Worker is READY and accepting tasks: test-worker")
    assert cache.client is api_client
    assert cache.pool is api_pool
