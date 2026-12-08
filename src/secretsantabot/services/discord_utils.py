from collections.abc import Mapping

import discord
from discord import Interaction, TextChannel
from discord.ui import LayoutView

from secretsantabot.bot import SantaBot
from secretsantabot.core.models import Participant
from secretsantabot.services.event_data import get_announcement_channel_id
from secretsantabot.storage.repository import EventRepository


async def create_participant_channel(
    user: discord.User | discord.Member,
    guild: discord.Guild,
    channel_category: discord.CategoryChannel | None,
) -> discord.TextChannel:
    """Create a private text channel for a participant.

    :param user: The user for whom the channel is being created.
    :type user: discord.User | discord.Member
    :param guild: The guild in which the channel is created.
    :type guild: discord.Guild
    :param channel_category: The category for the channel, or None for no category.
    :type channel_category: discord.CategoryChannel | None
    :return: The newly created private text channel.
    :rtype: discord.TextChannel
    """

    # Periods are not allowed in channel names, but a similar looking character (One Dot Leader or U+2024) is.
    channel_name = user.name.replace(".", "\u2024")
    overwrites: Mapping = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False),
        user: discord.PermissionOverwrite(read_messages=True),
        guild.me: discord.PermissionOverwrite(read_messages=True),
    }

    return await guild.create_text_channel(
        channel_name, overwrites=overwrites, category=channel_category
    )


async def get_participant_pfp(
    bot: SantaBot,
    participant: Participant,
    guild: discord.Guild | None = None,
) -> str:
    """Return the display avatar URL for a participant.

    Checks ``guild`` member cache first when provided, then the bot's user cache,
    falling back to fetching the user from Discord.

    :param bot: The bot instance used for user lookup.
    :type bot: SantaBot
    :param participant: Participant whose avatar URL is requested.
    :type participant: Participant
    :param guild: Optional guild to check for a guild-specific avatar, defaults to None.
    :type guild: discord.Guild | None, optional
    :return: URL of the participant's display avatar.
    :rtype: str
    """
    if guild is not None:
        member = guild.get_member(participant.user_id)
        if member is not None:
            return member.display_avatar.url

    user = bot.get_user(participant.user_id) or await bot.fetch_user(
        participant.user_id
    )
    return user.display_avatar.url


async def send_to_announcements(
    repository: EventRepository,
    interaction: Interaction,
    content: str | None = None,
    view: LayoutView | None = None,
):
    """Send a message or LayoutView to the guild's configured announcement channel.

    :param repository: Repository used to look up the announcement channel ID.
    :type repository: EventRepository
    :param interaction: Guild interaction providing context.
    :type interaction: Interaction
    :param content: Plain text content to send, defaults to None.
    :type content: str | None, optional
    :param view: LayoutView to send, defaults to None.
    :type view: LayoutView | None, optional
    :raises ValueError: If neither or both of ``content`` and ``view`` are provided.
    """
    assert interaction.guild is not None and interaction.guild_id is not None
    announcements_channel_id = await get_announcement_channel_id(
        repository, interaction.guild_id
    )
    assert announcements_channel_id is not None
    announcements_channel = interaction.guild.get_channel(announcements_channel_id)
    assert isinstance(announcements_channel, TextChannel)
    if content is not None and view is None:
        await announcements_channel.send(content)
    elif content is None and view is not None:
        await announcements_channel.send(view=view)
    else:
        raise ValueError(
            "send_to_announcements takes exactly ONE of either content or view."
        )

async def send_to_private_channel(
    participant: Participant,
    interaction: Interaction,
    content: str | None = None,
    view: LayoutView | None = None,
):
    """Send a message or LayoutView to a participant's private text channel.

    :param participant: Target participant whose private channel receives the message.
    :type participant: Participant
    :param interaction: Guild interaction providing the guild to resolve the channel from.
    :type interaction: Interaction
    :param content: Plain text content to send, defaults to None.
    :type content: str | None, optional
    :param view: LayoutView to send, defaults to None.
    :type view: LayoutView | None, optional
    :raises ValueError: If neither or both of ``content`` and ``view`` are provided.
    """
    assert interaction.guild is not None and interaction.guild_id is not None
    private_channel = interaction.guild.get_channel(participant.channel_id)
    assert isinstance(private_channel, TextChannel)
    if content is not None and view is None:
        await private_channel.send(content)
    elif content is None and view is not None:
        await private_channel.send(view=view)
    else:
        raise ValueError(
            "send_to_private_channel takes exactly ONE of either content or view."
        )