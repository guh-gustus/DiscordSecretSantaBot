from secretsantabot.core.models import EventState
import discord
from discord import TextChannel, app_commands
from discord.ext.commands import Cog

from secretsantabot.bot import SantaBot
from secretsantabot.core.exceptions import GuildNotConfiguredError
from secretsantabot.services.discord_utils import (
    get_participant_pfp,
    send_to_announcements,
)
from secretsantabot.services.event_data import get_all_participants, get_mention
from secretsantabot.services.event_management import (
    assign_participants,
    configure_guild, change_event_state,
)
from secretsantabot.ui.embeds import (
    AllAssignmentsListEmbed,
    AssignmentEmbed,
    TestPingsEmbed,
)


class EventManagement(Cog, name="event_management"):
    """
    A cog that manages commands for event hosts, including
    configuring participant roles and channel categories, testing private channel pings, and creating Secret Santa assignments.
    """

    def __init__(self, bot: SantaBot) -> None:
        """
        Initalizes the cog.

        :param bot: The bot in which this cog belongs to.
        :type bot: SantaBot
        """

        self.bot: SantaBot = bot

    @app_commands.command(
        name="configure_server",
        description="Set required roles, channels, & optionally, "
        "the category for private channels.",
    )
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.guild_only()
    async def secret_santa_config(
        self,
        interaction: discord.Interaction,
        role: discord.Role,
        announcement_channel: discord.TextChannel,
        channel_category: discord.CategoryChannel | None = None,
    ) -> None:
        """
        A hybrid command used to configure & prepare the bot for the server

        :param ctx: The context in which the command was invoked
        :type interaction: discord.Interaction
        :param role: The role which will be given to future 'participants'
        :type role: discord.Role
        :param channel_category: The channel category in which participants' private channels will be created, defaults to None
        :type channel_category: discord.CategoryChannel | None, optional
        :return: None
        """
        assert interaction.guild_id is not None

        await interaction.response.defer(ephemeral=True)

        await configure_guild(
            self.bot.repository,
            interaction.guild_id,
            role.id,
            announcement_channel.id,
            None if channel_category is None else channel_category.id,
        )

        channel_cat_reply = (
            ""
            if channel_category is None
            else f"\nChannel Category Set: {channel_category.name}"
        )
        await interaction.followup.send(
            f"Participant Role Set: {role.mention}"
            f"\nAnonuncement Channel Set: {announcement_channel.jump_url}"
            f"\n{channel_cat_reply}",
            ephemeral=True,
        )

    @app_commands.command(
        name="test_pings",
        description="Pings each owner of a private channel for testing.",
    )
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.guild_only()
    async def test_pings(self, interaction: discord.Interaction) -> None:
        """
        A command which attempts to ping all participants in their private channels, and reports all succeses and failures.

        :param ctx: The context in which the command was invoked
        :type interaction: discord.Interaction
        """
        assert interaction.guild_id is not None and interaction.guild is not None
        participants = await get_all_participants(
            self.bot.repository, interaction.guild_id
        )
        if participants is None:
            raise GuildNotConfiguredError()
        final_desc = ""
        all_pings_worked = True

        for participant in participants.values():
            try:
                channel = interaction.guild.get_channel(participant.channel_id)

                if not isinstance(channel, discord.TextChannel):
                    all_pings_worked = False
                    final_desc += (
                        f"{get_mention(participant)} :x:: "
                        "***Private Channel Does Not Exist.** Withdraw then sign up again.*\n"
                    )
                    continue

                await channel.send(
                    f"Hey {get_mention(participant)}! If you're reading this test message, "
                    "then everything is ready to go for the event!"
                )

            except Exception as err:
                all_pings_worked = False
                final_desc += f"{get_mention(participant)} :x:\n"
                self.bot.logger.error(err)
            else:
                final_desc += f"{get_mention(participant)} :white_check_mark:\n"
        await send_to_announcements(
            self.bot.repository,
            interaction,
            embed=TestPingsEmbed(
                desc=final_desc.rstrip(), all_pings_worked=all_pings_worked
            ),
        )

    @app_commands.command(
        name="create_assignments",
        description="Assigns every participant a secret santa, and alerts them in their private channel.",
    )
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.guild_only()
    async def create_assignments(
        self,
        interaction: discord.Interaction,
        show_assignments: bool = True,
        private_response: bool = True,
    ) -> None:
        """
        A command which assigns every participant a secret santa, sends
        them an embed in their private channel. Then optionally responds
        to the context with a summary.

        :param ctx: The context in which the command was invoked
        :type interaction: discord.Interaction
        :param show_assignments: Whether or not the response shows users' assignments, defaults to True
        :type show_assignments: bool, optional
        :param private_response: Whether or not the response is ephemeral assignments defaults to True
        :type private_response: bool, optional
        """

        assert interaction.guild is not None and interaction.guild_id is not None

        await interaction.response.defer(ephemeral=private_response)

        assignments = await assign_participants(
            self.bot.repository, interaction.guild_id
        )

        for santa, recipient in assignments:
            santa_channel = interaction.guild.get_channel(santa.channel_id)
            assert type(santa_channel) is TextChannel
            await santa_channel.send(
                embed=AssignmentEmbed(
                    recipient,
                    await get_participant_pfp(self.bot, recipient, interaction.guild),
                )
            )

        if show_assignments:
            await interaction.followup.send(
                embed=AllAssignmentsListEmbed(assignments),
                ephemeral=private_response,
            )
        else:
            await interaction.followup.send(
                embed=AllAssignmentsListEmbed(), ephemeral=private_response
            )

        await send_to_announcements(
            self.bot.repository,
            interaction,
            "All assignments generated! The secret santa event has now begun. If you are a participant please do not leave the server without first speaking to an event host. ",
        )

    @app_commands.command(
        name="end_event",
        description="Ends the active secret santa event.",
    )
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.guild_only()
    async def end_event(
        self,
        interaction: discord.Interaction,
        ) -> None:
        assert interaction.guild_id is not None
        
        await interaction.response.send_message(
                "Ending event...", ephemeral=True
            )
        await change_event_state(self.bot.repository, interaction.guild_id, EventState.REGISTRATION_OPEN)
        await send_to_announcements(self.bot.repository, interaction,"The secret santa event is now over! Exchange gifts with your recipient if you haven't already.")

async def setup(bot) -> None:
    await bot.add_cog(EventManagement(bot))
