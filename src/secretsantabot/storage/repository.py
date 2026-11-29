from abc import ABC

from secretsantabot.core.models import GuildEvent


class EventRepository(ABC):
    async def get(self, guild_id: int) -> GuildEvent | None:
        """Retrieve a guild's event, or None if not configured."""

    async def save(self, event: GuildEvent) -> None:
        """Persist a new or updated guild event."""

    async def delete(self, guild_id: int) -> None:
        """Remove a guild's event data."""
