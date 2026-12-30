"""Redis 7 must not be probed for maintenance notifications."""

# Third-Party Dependencies
import pytest
from redis.asyncio import ConnectionPool

# Local Dependencies
from src.core.utils.redis_options import MAINT_NOTIFICATIONS_DISABLED

pytestmark = pytest.mark.unit


def test_disabled_maint_notifications_are_not_attached_to_connections() -> None:
    pool = ConnectionPool.from_url(
        "redis://localhost:6379/0",
        maint_notifications_config=MAINT_NOTIFICATIONS_DISABLED,
    )
    connection = pool.connection_class(**pool.connection_kwargs)

    assert connection.get_protocol() == 3
    assert connection.maint_notifications_config is None
