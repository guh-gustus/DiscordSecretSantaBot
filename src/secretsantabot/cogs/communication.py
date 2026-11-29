from discord import Interaction, TextChannel, app_commands
from discord.ext.commands import Cog

from secretsantabot.bot import SantaBot
from secretsantabot.core.exceptions import (
    CommandError,
    EventError,
)
from secretsantabot.services.discord_utils import get_participant_pfp
from secretsantabot.services.event_data import (
    get_recipient,
    get_santa,
    save_request,
)
from secretsantabot.ui.embeds import (
    AskConfirmationEmbed,
    ConfirmationView,
    ConfirmResponseEmbed,
    ReponseEmbed,
    RequestEmbed,
    SeeRequestEmbed,
)


class Communication(Cog, name="communication"):
    """A cog that handles communication between santas & their recipients"""

    def __init__(self, bot: SantaBot) -> None:
        """
        Initalizes the cog.

        :param bot: The bot in which this cog belongs to.
        :type bot: SantaBot
        """

        self.bot: SantaBot = bot

    @app_commands.command(
        name="request", description="Submit your request for your secret santa."
    )
    @app_commands.guild_only()
    async def request(self, interaction: Interaction, request: str) -> None:
        """
        A command which prompts a user for their request, and saves it to a file

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :param request: The user's request
        :type request: str
        :raises discord.ext.commands.UserInputError: If request is over 1000 characters long.
        """
        assert interaction.guild_id is not None

        await interaction.response.defer(ephemeral=True)

        if len(request) > 1000:
            raise CommandError(
                f"Your request was too long ({len(request)}/1000 Characters). Keep under the maximum of 1000 characters."
            )
        saved_request = await save_request(
            self.bot.repository, interaction.guild_id, interaction.user.id, request
        )
        assert saved_request is not None
        await interaction.followup.send(
            embed=RequestEmbed(saved_request), ephemeral=True
        )

    @app_commands.command(
        name="see_request", description="See what your assignment has requested.."
    )
    @app_commands.guild_only()
    async def see_request(self, interaction: Interaction) -> None:
        """
        A command which shows the user their assignment's request as is currently saved

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :raises MissingAssignment: If the user does not have an 'assignment' attribute saved.
        """
        assert interaction.guild_id is not None
        recipient = await get_recipient(
            self.bot.repository, interaction.guild_id, interaction.user.id
        )
        if recipient is None:
            raise EventError(
                "Couldn't find your recipient: Did they leave? Speak to a host."
            )
        if recipient.request is None:
            raise CommandError(
                "Couldn't get your recipient's request, maybe they didn't make one! Try again and/or use /ask"
            )

        await interaction.response.send_message(
            embed=SeeRequestEmbed(
                recipient.request,
                await get_participant_pfp(self.bot, recipient, interaction.guild),
            ),
            ephemeral=True,
        )

    @app_commands.command(
        name="ask", description="anonymously ask your recipient a question"
    )
    @app_commands.guild_only()
    async def ask(self, interaction: Interaction, question: str):
        """
        A command which sends an anonymous message to the participant's recipient.

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :raises MissingAssignment: If the user does not have an 'assignment' attribute saved.
        """

        assert interaction.guild_id is not None and interaction.guild is not None

        recipient = await get_recipient(
            self.bot.repository, interaction.guild_id, interaction.user.id
        )

        if recipient is None:
            raise EventError(
                "Couldn't find your recipient: Did they leave? Speak to a host."
            )
        await interaction.response.send_message(
            embed=AskConfirmationEmbed(question),
            view=ConfirmationView(question, recipient),
            ephemeral=True,
        )

    @app_commands.command(
        name="respond", description="Respond to your Secret Santa's Question"
    )
    @app_commands.guild_only()
    async def respond(self, interaction: Interaction, response: str):
        """
        A command which sends an anonymous message to the participant's recipient.

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :raises MissingAssignment: If the user does not have an 'assignment' attribute saved.
        """
        assert interaction.guild_id is not None and interaction.guild is not None
        santa = await get_santa(
            self.bot.repository, interaction.guild_id, interaction.user.id
        )
        if santa is None:
            raise EventError(
                "Couldn't find your santa: Did they leave? Speak to a host."
            )
        channel = interaction.guild.get_channel(santa.channel_id)
        assert isinstance(channel, TextChannel)

        await channel.send(embed=ReponseEmbed(response, santa))
        await interaction.response.send_message(
            embed=ConfirmResponseEmbed(True), ephemeral=True
        )


async def setup(bot) -> None:
    await bot.add_cog(Communication(bot))
