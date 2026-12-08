from abc import ABC

from secretsantabot.core.models import GuildEvent


class EventRepository(ABC):
    """Abstract interface for persisting and retrieving guild Secret Santa events."""

    async def get(self, guild_id: int) -> GuildEvent | None:
        """Retrieve a guild's event, or None if not configured.

        :param guild_id: Discord guild ID.
        :type guild_id: int
        :return: The guild's event record, or None if not found.
        :rtype: GuildEvent | None
        """

    async def save(self, event: GuildEvent) -> None:
        """Persist a new or updated guild event.

        :param event: Guild event model to store.
        :type event: GuildEvent
        """

    async def delete(self, guild_id: int) -> None:
        """Remove a guild's event data.

        :param guild_id: Discord guild ID whose event should be deleted.
        :type guild_id: int
        """
