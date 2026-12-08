from secretsantabot.core.exceptions import CommandError, GuildNotConfiguredError
from secretsantabot.core.models import EventState, GuildEvent, Participant
from secretsantabot.storage.repository import EventRepository


async def get_guild(
    repository: EventRepository,
    guild_id: int,
) -> GuildEvent | None:
    return await repository.get(guild_id)


async def get_all_participants(
    repository: EventRepository,
    guild_id: int,
) -> dict[int, Participant] | None:
    guild = await repository.get(guild_id)
    return None if guild is None else guild.participants


async def save_guild(
    repository: EventRepository,
    guild_event: GuildEvent,
) -> None:
    return await repository.save(guild_event)


def get_mention(participant: Participant) -> str:
    return f"<@{participant.user_id}>"


async def save_request(
    repository: EventRepository, guild_id: int, participant_id: int, request: str
) -> str | None:
    guild = await get_guild(repository, guild_id)
    if guild is None:
        raise GuildNotConfiguredError()
    if participant_id not in guild.participants:
        raise CommandError("You must be registered for the current event in order to make a request. Use /signup")
    guild.participants[participant_id].request = request
    await save_guild(repository, guild)
    return guild.participants[participant_id].request


async def get_recipient(
    repository: EventRepository, guild_id: int, participant_id: int
) -> Participant | None:
    guild = await get_guild(repository, guild_id)
    if guild is None:
        raise GuildNotConfiguredError()
    if participant_id not in guild.participants or guild.state != EventState.ACTIVE:
        raise CommandError("You must be registered for an active event.")
    recipient_id = guild.participants[participant_id].recipient_id
    assert recipient_id is not None
    return guild.participants[recipient_id]

async def get_santa(
    repository: EventRepository, guild_id: int, participant_id: int
) -> Participant | None:
    guild = await get_guild(repository, guild_id)
    if guild is None:
        raise GuildNotConfiguredError()
    if participant_id not in guild.participants or guild.state != EventState.ACTIVE:
        raise CommandError("You must be registered for an active event.")
    santa_id = guild.participants[participant_id].santa_id
    assert santa_id is not None
    return guild.participants[santa_id]

async def get_announcement_channel_id(
    repository: EventRepository,
    guild_id: int,
) -> int | None:
    guild = await repository.get(guild_id)
    return None if guild is None else guild.announcement_channel_id