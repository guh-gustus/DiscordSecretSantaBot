import discord
from discord import CategoryChannel, Guild, Interaction, Member, Role, app_commands
from discord.ext.commands import Cog

from secretsantabot.bot import SantaBot
from secretsantabot.core.exceptions import CommandError, GuildNotConfiguredError
from secretsantabot.core.models import GuildEvent, Participant
from secretsantabot.services.discord_utils import create_participant_channel
from secretsantabot.services.event_data import get_guild, save_guild
from secretsantabot.services.registration import (
    register_participant,
    unregister_participant,
)
from secretsantabot.ui.participant_views import build_signup_view, build_withdraw_view


class Registration(Cog, name="registration"):
    """A cog that handles commands related to registration for a secret santa event"""

    def __init__(self, bot: SantaBot) -> None:
        """
        Initalizes the cog.

        :param bot: The bot in which this cog belongs to.
        :type bot: SantaBot
        """

        self.bot: SantaBot = bot

    @app_commands.command(name="signup", description="Sign up for the next event.")
    @app_commands.guild_only()
    async def signup(self, interaction: Interaction) -> None:
        """
        A command which gives the user the participant role, and creates their private channel

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :raises discord.ext.commands.UserInputError: If the user already has the participant role
        """
        assert (
            isinstance(interaction.user, discord.Member)
            and interaction.guild is not None
            and interaction.guild_id is not None
        )

        await interaction.response.defer(ephemeral=True)

        self.bot.logger.debug(f"User {interaction.user.id} attempting to signup")
        guild = await get_guild(self.bot.repository, interaction.guild_id)
        role = _parse_participant_role(interaction.user, guild, interaction.guild)
        assert guild is not None

        if interaction.user.id in guild.participants:
            raise CommandError(
                "You're already signed up! If you no longer wish "
                "to participate (Or if something's bugged), use the 'withdraw' command first!"
            )

        await interaction.user.add_roles(role)

        channel_category = (
            None
            if guild.category_id is None
            else interaction.guild.get_channel(guild.category_id)
        )

        assert channel_category is None or isinstance(channel_category, CategoryChannel)

        channel = await create_participant_channel(
            interaction.user, interaction.guild, channel_category
        )

        register_participant(
            guild,
            Participant(
                guild_id=guild.guild_id,
                user_id=interaction.user.id,
                channel_id=channel.id,
            ),
        )

        await save_guild(self.bot.repository, guild)

        await interaction.followup.send(
            view=build_signup_view(channel.jump_url), ephemeral=True
        )

    @app_commands.command(name="withdraw", description="Withdraw from the next event.")
    @app_commands.guild_only()
    async def withdraw(self, interaction: Interaction) -> None:
        """
        Removes the participant role from the user, if they have it, and deletes their private channel, if it exists.

        :param ctx: The context in which the command was invoked
        :type ctx: Context
        :raises discord.ext.commands.UserInputError: If the user does not have the participant role, and their UID is not saved
        """
        assert (
            isinstance(interaction.user, discord.Member)
            and interaction.guild is not None
            and interaction.guild_id is not None
        )

        await interaction.response.defer(ephemeral=True)

        self.bot.logger.debug(f"User {interaction.user.id} attempting to withdraw")
        guild = await get_guild(self.bot.repository, interaction.guild_id)
        role = _parse_participant_role(interaction.user, guild, interaction.guild)
        assert guild is not None

        participant = unregister_participant(guild, interaction.user.id)

        await interaction.user.remove_roles(role)

        channel = interaction.guild.get_channel(participant.channel_id)

        if channel is None:
            return  # TODO: Handle

        await channel.delete(reason="User withdrew via command.")

        await save_guild(self.bot.repository, guild)

        await interaction.followup.send(view=build_withdraw_view(), ephemeral=True)


async def setup(bot) -> None:
    await bot.add_cog(Registration(bot))


def _parse_participant_role(
    member: Member, guild_event: GuildEvent | None, interaction_guild: Guild
) -> Role:
    if guild_event is None or guild_event.participant_role_id is None:
        raise GuildNotConfiguredError()
    role = interaction_guild.get_role(guild_event.participant_role_id)
    if role is None:
        raise GuildNotConfiguredError()
    return role
