from secretsantabot.core.exceptions import CommandError, GuildNotConfiguredError
from secretsantabot.core.models import EventState, GuildEvent, Participant
from secretsantabot.storage.repository import EventRepository


async def get_guild(
    repository: EventRepository,
    guild_id: int,
) -> GuildEvent | None:
    """Retrieve a guild's event record from the repository.

    :param repository: Event repository instance.
    :type repository: EventRepository
    :param guild_id: Discord guild ID.
    :type guild_id: int
    :return: The guild's event record, or None if not configured.
    :rtype: GuildEvent | None
    """
    return await repository.get(guild_id)


async def get_all_participants(
    repository: EventRepository,
    guild_id: int,
) -> dict[int, Participant] | None:
    """Retrieve all registered participants for a guild keyed by user ID.

    :param repository: Event repository instance.
    :type repository: EventRepository
    :param guild_id: Discord guild ID.
    :type guild_id: int
    :return: Mapping of user IDs to participants, or None if the guild is not configured.
    :rtype: dict[int, Participant] | None
    """
    guild = await repository.get(guild_id)
    return None if guild is None else guild.participants


async def save_guild(
    repository: EventRepository,
    guild_event: GuildEvent,
) -> None:
    """Persist a guild event record to the repository.

    :param repository: Event repository instance.
    :type repository: EventRepository
    :param guild_event: Guild event model to save.
    :type guild_event: GuildEvent
    """
    return await repository.save(guild_event)


def get_mention(participant: Participant) -> str:
    """Format a Discord user mention string for a participant.

    :param participant: Participant to mention.
    :type participant: Participant
    :return: Discord mention string in ``<@user_id>`` format.
    :rtype: str
    """
    return f"<@{participant.user_id}>"


async def save_request(
    repository: EventRepository, guild_id: int, participant_id: int, request: str
) -> str | None:
    """Save a participant's gift request and persist the guild event.

    :param repository: Event repository instance.
    :type repository: EventRepository
    :param guild_id: Discord guild ID.
    :type guild_id: int
    :param participant_id: Discord user ID of the participant.
    :type participant_id: int
    :param request: Request text submitted by the participant.
    :type request: str
    :return: The saved request text.
    :rtype: str | None
    :raises GuildNotConfiguredError: If the guild has not been configured.
    :raises CommandError: If the user is not registered for the event.
    """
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
    """Retrieve the recipient assigned to a participant in an active event.

    :param repository: Event repository instance.
    :type repository: EventRepository
    :param guild_id: Discord guild ID.
    :type guild_id: int
    :param participant_id: Discord user ID of the Secret Santa.
    :type participant_id: int
    :return: The assigned recipient participant.
    :rtype: Participant | None
    :raises GuildNotConfiguredError: If the guild has not been configured.
    :raises CommandError: If the user is not registered or the event is not active.
    """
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
    """Retrieve the Secret Santa assigned to a participant in an active event.

    :param repository: Event repository instance.
    :type repository: EventRepository
    :param guild_id: Discord guild ID.
    :type guild_id: int
    :param participant_id: Discord user ID of the recipient.
    :type participant_id: int
    :return: The assigned Secret Santa participant.
    :rtype: Participant | None
    :raises GuildNotConfiguredError: If the guild has not been configured.
    :raises CommandError: If the user is not registered or the event is not active.
    """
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
    """Retrieve the configured announcement channel ID for a guild.

    :param repository: Event repository instance.
    :type repository: EventRepository
    :param guild_id: Discord guild ID.
    :type guild_id: int
    :return: Announcement channel ID, or None if the guild is not configured or has none set.
    :rtype: int | None
    """
    guild = await repository.get(guild_id)
    return None if guild is None else guild.announcement_channel_id