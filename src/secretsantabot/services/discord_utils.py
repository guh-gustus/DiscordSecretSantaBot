from secretsantabot.core.models import Participant
from secretsantabot.bot import SantaBot
from collections.abc import Mapping

import discord


async def create_participant_channel(
    user: discord.User | discord.Member,
    guild: discord.Guild,
    channel_category: discord.CategoryChannel | None,
) -> discord.TextChannel:
    """
    A helper method which creates a private text channel for a participant

    :param user: The user in which the channel is being created for
    :type user: discord.User | discord.Member
    :param guild: The guild in which the channel is being created in
    :type guild: discord.Guild
    :param channel_category: The category in which the channel is being created in, or no channel
    :type channel_category: discord.CategoryChannel | None
    :return: The private text channel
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
    if guild is not None:
        member = guild.get_member(participant.user_id)
        if member is not None:
            return member.display_avatar.url

    user = bot.get_user(participant.user_id) or await bot.fetch_user(
        participant.user_id
    )
    return user.display_avatar.url