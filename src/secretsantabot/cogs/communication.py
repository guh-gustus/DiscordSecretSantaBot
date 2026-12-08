from secretsantabot.core.models import EventState
from secretsantabot.ui.modals import RequestModal, CommunicationModal
from discord import Interaction, TextChannel, app_commands
from discord.ext.commands import Cog

from secretsantabot.bot import SantaBot
from secretsantabot.core.exceptions import (
    CommandError,
    EventError,
)
from secretsantabot.services.discord_utils import get_participant_pfp, send_to_private_channel
from secretsantabot.services.event_data import (
    save_request, get_guild,
)
from secretsantabot.ui.participant_views import build_communication_view

class Communication(Cog, name="communication"):
    """A cog that handles communication between Secret Santas and their recipients."""

    def __init__(self, bot: SantaBot) -> None:
        """Initialize the cog.

        :param bot: The bot instance this cog belongs to.
        :type bot: SantaBot
        """

        self.bot: SantaBot = bot

    @app_commands.command(
        name="request", description="Submit your request for your secret santa."
    )
    @app_commands.guild_only()
    async def request(self, interaction: Interaction) -> None:
        """Prompt the participant with a modal to submit or update their gift request.

        Saves the request, posts it to the participant's private channel, and forwards
        the update to their Secret Santa if the event is active.

        :param interaction: The slash command interaction.
        :type interaction: Interaction
        """
        assert interaction.guild_id is not None
        guild = await get_guild(self.bot.repository, interaction.guild_id)
        assert guild is not None
        author = guild.participants[interaction.user.id]

        
        modal = RequestModal(author.request)
        await interaction.response.send_modal(modal)
        await modal.wait()

        if modal.request is None or modal.interaction is None:
            return  # timed out, nothing to do
        
        await save_request(
            self.bot.repository, interaction.guild_id, interaction.user.id, modal.request
        )

        await modal.interaction.response.send_message(
            "Your request has been saved!", ephemeral=True
        )

        await send_to_private_channel(author, interaction, view=build_communication_view("You requested", modal.request))
        
        if guild.state == EventState.ACTIVE:
            assert author.santa_id is not None
            santa = guild.participants[author.santa_id]
            await send_to_private_channel(santa, interaction, view=build_communication_view("Your recipient updated their request", modal.request))


    @app_commands.command(
        name="ask", description="anonymously ask your recipient a question"
    )
    @app_commands.guild_only()
    async def ask(self, interaction: Interaction):
        """Open a modal to anonymously ask the caller's assigned recipient a question.

        :param interaction: The slash command interaction.
        :type interaction: Interaction
        :raises CommandError: If there is no active event or the caller is not a participant.
        :raises EventError: If the caller has no assigned recipient.
        """
        assert interaction.guild_id is not None and interaction.guild is not None
        
        guild = await get_guild(self.bot.repository, interaction.guild_id)        
        if guild is None or guild.state != EventState.ACTIVE or interaction.user.id not in guild.participants:
            raise CommandError("This command can only be run when you're a participant in an active event!")

        modal = CommunicationModal()
        await interaction.response.send_modal(modal)
        await modal.wait()
        if modal.communication is None:
            return

        
        author = guild.participants[interaction.user.id]
        
        if author.recipient_id is None:
            raise EventError(
                "Couldn't find your recipient: Did they leave? Speak to a host."
            )
        
        recipient = guild.participants[author.recipient_id]
        await send_to_private_channel(author, interaction, view=build_communication_view("You asked your recipient:", modal.communication))
        await send_to_private_channel(recipient, interaction, view=build_communication_view("Your Secret Santa wants to know:", modal.communication))

    @app_commands.command(
        name="respond", description="Respond to your Secret Santa's Question"
    )
    @app_commands.guild_only()
    async def respond(self, interaction: Interaction, response: str):
        """Open a modal to anonymously send a message to the caller's Secret Santa.

        :param interaction: The slash command interaction.
        :type interaction: Interaction
        :param response: Unused command parameter; the message text is collected from the modal.
        :type response: str
        :raises CommandError: If there is no active event or the caller is not a participant.
        :raises EventError: If the caller has no assigned Secret Santa.
        """
        assert interaction.guild_id is not None and interaction.guild is not None
        
        guild = await get_guild(self.bot.repository, interaction.guild_id)        
        if guild is None or guild.state != EventState.ACTIVE or interaction.user.id not in guild.participants:
            raise CommandError("This command can only be run when you're a participant in an active event!")

        modal = CommunicationModal()
        await interaction.response.send_modal(modal)
        await modal.wait()
        if modal.communication is None:
            return
        
        author = guild.participants[interaction.user.id]
        
        if author.santa_id is None:
            raise EventError(
                "Couldn't find your secret santa: Did they leave? Speak to a host."
            )
        
        santa = guild.participants[author.santa_id]
        await send_to_private_channel(author, interaction, view=build_communication_view("You told your Santa:", modal.communication))
        await send_to_private_channel(santa, interaction, view=build_communication_view("Your recipient says:", modal.communication))


async def setup(bot) -> None:
    """Register the Communication cog with the bot.

    :param bot: The bot instance to add the cog to.
    :type bot: SantaBot
    """
    await bot.add_cog(Communication(bot))
