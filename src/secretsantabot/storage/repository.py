from abc import ABC

from secretsantabot.core.models import GuildEvent, Participant


class EventRepository(ABC):
    async def get_guild(self, guild_id: int) -> GuildEvent | None:
        """Retrieve a guild's event, or None if not configured."""
        
    async def get_participant(self, guild_id: int, user_id: int) -> Participant | None:
        """Retrieve a participant from an event, or None if non-existant."""

    async def save_guild(self, event: GuildEvent) -> None:
        """Persist a new or updated guild event."""
        
    async def save_participant(self, guild_id: int, participant: Participant) -> None:
        """Persist a new or updated participant."""

    async def delete_guild(self, guild_id: int) -> None:
        """Remove a guild's event data."""

    async def delete_participant(self, guild_id: int, participant_id: int) -> None:
        """Remove a participant's data."""