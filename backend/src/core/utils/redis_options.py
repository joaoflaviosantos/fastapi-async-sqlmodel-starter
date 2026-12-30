"""Shared options for Redis clients.

redis-py 8 probes ``CLIENT MAINT_NOTIFICATIONS`` on every new asyncio
connection. Redis 7 does not implement that subcommand, and the client logs
the failure. These deployments stay on Redis 7, so the probe stays off.
"""

# Third-Party Dependencies
from redis.maint_notifications import MaintNotificationsConfig

# ``enabled=False`` skips the handshake. The library default, ``"auto"``,
# still sends the command and logs the unknown-subcommand failure.
MAINT_NOTIFICATIONS_DISABLED = MaintNotificationsConfig(enabled=False)
