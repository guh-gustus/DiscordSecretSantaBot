import logging
from random import shuffle

from secretsantabot.core.exceptions import CommandError, GuildNotConfiguredError
from secretsantabot.core.models import EventState, GuildEvent, Participant
from secretsantabot.services.event_data import (
    get_guild,
    save_guild,
)
from secretsantabot.storage.repository import EventRepository

logger = logging.getLogger(__name__)


async def configure_guild(
    repository: EventRepository,
    guild_id: int,
    role_id: int,
    announcement_channel_id: int,
    category_id: int | None = None,
) -> None:
    current_guild: GuildEvent | None = await get_guild(repository, guild_id)

    if current_guild is None:
        logger.info(f"Configuring new guild: {guild_id}")
        current_guild = GuildEvent(
            guild_id=guild_id,
            participant_role_id=role_id,
            announcement_channel_id=announcement_channel_id,
            category_id=category_id,
        )
    elif current_guild.state == EventState.ACTIVE:
        raise CommandError("Can't configure server during an active event!")
    else:
        current_guild.participant_role_id = role_id
        current_guild.announcement_channel_id = announcement_channel_id
        current_guild.category_id = category_id

    logger.info(f"Guild {guild_id}, Participant Role: {role_id}")
    logger.info(f"Guild {guild_id}, Announcement Channel: {announcement_channel_id}")
    if category_id is not None:
        logger.info(f"Guild {guild_id}, Channel Category: {category_id}")

    return await save_guild(repository, current_guild)


async def assign_participants(
    repository: EventRepository, guild_id: int
) -> list[tuple[Participant, Participant]]:

    assignments: list[tuple[Participant, Participant]] = []
    guild: GuildEvent | None = await get_guild(repository, guild_id)
    if guild is None:
        raise GuildNotConfiguredError()
    elif len(guild.participants) < 2:
        raise CommandError("Not enough participants! You must have at least 2.")
    participant_ids = list(guild.participants.keys())
    shuffle(participant_ids)

    for i, current_id in enumerate(participant_ids):
        recipient_id = participant_ids[(i + 1) % len(participant_ids)]
        guild.participants[current_id].recipient_id = recipient_id
        guild.participants[recipient_id].santa_id = current_id

        assignments.append(
            (guild.participants[current_id], guild.participants[recipient_id])
        )

    guild.state = EventState.ACTIVE

    await save_guild(repository, guild)

    return assignments

async def change_event_state(
    repository: EventRepository, guild_id: int, state: EventState
) -> None:

    guild: GuildEvent | None = await get_guild(repository, guild_id)
    if guild is None:
        raise GuildNotConfiguredError()
    
    if guild.state == state == EventState.REGISTRATION_OPEN:
        raise CommandError("Could not end event, no active event.")
    elif guild.state == state == EventState.ACTIVE:
        raise CommandError("Could not start event, there is already an active event.")
    else:
        guild.state = state

    await save_guild(repository, guild)