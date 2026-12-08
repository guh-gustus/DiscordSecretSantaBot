import discord
from discord.ui import Modal, TextInput

class RequestModal(Modal, title="Secret Santa Request"):
    """Modal prompting a participant to submit or update their Secret Santa gift request."""

    def __init__(self, existing_request: str | None = None) -> None:
        """Initialize the request modal, optionally prefilling an existing request.

        :param existing_request: Participant's current request text, defaults to None.
        :type existing_request: str | None, optional
        """
        super().__init__()
        self.request_input = TextInput(
            label="Request:",
            style=discord.TextStyle.paragraph,
            placeholder=existing_request,
            default=existing_request,    
            min_length=0,
            max_length=4000,                    # Discord's hard cap is 4000
            required=True,
        )
        self.add_item(self.request_input)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        """Store the submitted request and interaction, then close the modal.

        :param interaction: Modal submission interaction.
        :type interaction: discord.Interaction
        """
        self.request = self.request_input.value
        self.interaction = interaction 
        self.stop()

class CommunicationModal(Modal, title="Secret Santa Communication"):
    """Modal prompting a participant for an anonymous message to their Santa or recipient."""

    def __init__(self) -> None:
        """Initialize the communication modal with a required message text input."""
        super().__init__()
        self.communication_input = TextInput(
            label="What Do You Want To Say?",
            style=discord.TextStyle.paragraph,
            placeholder="Nothing that might give break the secret!",
            default="",    
            min_length=5,
            max_length=4000,                    # Discord's hard cap is 4000
            required=True,
        )
        self.add_item(self.communication_input)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        """Store the submitted message, acknowledge the submission ephemerally, and stop the modal.

        :param interaction: Modal submission interaction.
        :type interaction: discord.Interaction
        """
        self.communication = self.communication_input.value
        await interaction.response.send_message("Sending!", ephemeral=True)
        self.stop()