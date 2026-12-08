import discord
from discord.ui import Modal, TextInput

class RequestModal(Modal, title="Secret Santa Request"):
    def __init__(self, existing_request: str | None = None) -> None:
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
        self.request = self.request_input.value
        self.interaction = interaction 
        self.stop()

class CommunicationModal(Modal, title="Secret Santa Communication"):
    def __init__(self) -> None:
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
        self.communication = self.communication_input.value
        await interaction.response.send_message("Sending!", ephemeral=True)
        self.stop()