from secretsantabot.services.event_data import get_mention
from secretsantabot.core.models import Participant
from dataclasses import field

from discord import ButtonStyle, Color, Embed, Interaction
from discord.ui import View, button

RED = Color(0xf52565)
GREEN = Color(0x58c482)
BLUE = Color(0x346eeb)

class WithdrawEmbed(Embed):
    """An embed for when a user withdraws"""
    
    
    def __init__(self):
        """
        Initializes a formatted embed.
        """

        super().__init__(
            color=BLUE,
            title="Withdrawal Successful",
            description="You are no longer a participant. You will not recieve an assignment, "
                           "and your private channel is deleted. If you wish to rejoin, use the `signup` command!",
        )


class SignUpEmbed(Embed):
    """An embed for when a user signs up"""

    
    def __init__(self, channel_jump_url: str):
        """
        Initializes a formatted embed.

        :param channel_jump_url: A link to jump to the user's private channel
        :type channel_jump_url: str
        """


        super().__init__(
            color = GREEN,
            title = "Sign Up Successful",
            description = "You are now a participant! You will recieve an assignment in "
                          f"your own private channel ({channel_jump_url}) When a host starts an event!\n"
                          "If you wish to withdraw, use the `withdraw` command.",
        )


class RequestEmbed(Embed):
    """An embed for when a user makes a request"""


    def __init__(self, request: str):
        """
        Initializes a formatted embed.

        :param request: The request the user made
        :type request: str
        """


        super().__init__(
            color=BLUE,
            title="Request Successful"
        )
        self.add_field(name="You Requested", value=request)

class SeeRequestEmbed(Embed):
    """An embed for when a user checks their assignment's request"""


    def __init__(self, request: str, pfp_url: str):
        """
        Initializes a formatted embed.

        :param assignment: The user's assigned user
        :type assignment: dict[str, str | int]
        """


        super().__init__(
            color=BLUE,
            title=f"Request",
            description=f"\"{request}\""
        )
        self.set_thumbnail(url=pfp_url)


class AssignmentEmbed(Embed):
    """An embed to announce a user's assignment"""


    def __init__(self, recipient: Participant, pfp_url: str):
        """
        Initializes a formatted embed.

        :param assignment: The user's assigned recipient
        :type assignment: Participant
        """


        super().__init__(
            color=GREEN,
            title="Your gift recipient is...",
            description=f"# ||{get_mention(recipient)}||"
        )
        self.add_field(name="They requested", value=recipient.request, inline=True)
        self.set_thumbnail(url=pfp_url)


class ErrorEmbed(Embed):
    """An embed for when a command had failed due to an error"""


    def __init__(self, err: Exception|str):
        """
        Initializes a formatted embed.

        :param err: The description of an error
        :type err: Exception
        """

        super().__init__(
            color=RED,
            title="Command Failed",
            description=err
        )

class AllAssignmentsListEmbed(Embed):
    """An embed for when a host generates assignments"""


    def __init__(self, assignments: list[tuple[Participant, Participant]]|None = None):
        """
        Initializes a formatted embed.

        :param assignment_list: A key value pairing of which user was assigned to who, or nothing, defaults to None
        :type assignment_list: dict[str, str] | None, optional
        """


        final_desc = ""
        if assignments is not None:
            for santa, recipient in assignments:
                final_desc += f"{get_mention(santa)} :gift: :arrow_right: {get_mention(recipient)}\n"

        super().__init__(
            color=BLUE,
            title="Assignments Generated",
            description=final_desc.rstrip()
        )

class TestPingsEmbed(Embed):
    """An embed for when a host tests pings"""


    def __init__(self, desc: str, all_pings_worked: bool = True):
        """
        Initializes a formatted embed.

        :param desc: A description stating all users attempted to ping, and whether or not it worked
        :type desc: str
        :param all_pings_worked: whether or not all pings worked, defaults to True
        :type all_pings_worked: bool, optional
        """


        color = GREEN if all_pings_worked else RED
        title = "All Pings Sucessful" if all_pings_worked else "Some Pings Failed"
        super().__init__(
            color=color,
            title=title,
            description=desc
        )

class AskConfirmationEmbed(Embed):
    """An embed to get confirmation when sending an ask"""


    def __init__(self, message: str):
        """
        Initializes a formatted embed.

        :param message: The message the user is attempting to send
        :type message: str
        """


        desc = f"```{message}```\n\nMake sure your recipient can't identify you from this!"
        super().__init__(
            color=BLUE,
            title="You are sending:",
            description=desc
        )

class ConfirmResponseEmbed(Embed):

    def __init__(self, sent: bool):
        """
        Initializes a formatted embed.

        :param sent: whether or not the user sent the message
        :type sent: bool, 
        """


        title = "Message sent sucessfully!" if sent else "Message **not** sent!"
        super().__init__(
            color=GREEN if sent else RED,
            title=title
        )

class QuestionEmbed(Embed):
    """An embed to for a question"""
    
    def __init__(self, question: str, recipient: Participant):
        """
        Initializes a formatted embed.

        :param question: The question a user asked
        :type question: str
        :param mention: The mention of the user being asked
        :type question: str
        """

        super().__init__(
            color=BLUE,
            title=f"Your Secret Santa wants to Know:",
            description=f"{question}\n\n{get_mention(recipient)}"
        )

class ReponseEmbed(Embed):
    """An embed for a response to a question"""
    
    def __init__(self, response: str, secret_santa: Participant):
        """
        Initializes a formatted embed.

        :param question: The question a user asked
        :type question: str
        :param mention: The mention of the user being asked
        :type question: str
        """

        super().__init__(
            color=BLUE,
            title=f"Your Recipient Says:",
            description=f"{response}\n\n{get_mention(secret_santa)}"
        )

class ConfirmationView(View):
    """A view to confirm whether a user would or would not like to send a message"""

    def __init__(self, message: str, recipient: Participant):
        self.message = message
        self.recipient = recipient
        super().__init__()

    @button(label='Send',style=ButtonStyle.green, row=0, custom_id="a")
    async def confirm_callback(self, interaction: Interaction, button: button):
        channel = interaction.guild.get_channel(self.recipient.channel_id)
        await channel.send(embed=QuestionEmbed(self.message, self.recipient), view=None)
        await self.disable_buttons(interaction, True)

    @button(label='Don\'t Send',style=ButtonStyle.red, row=0, custom_id="b")
    async def deny_callback (self, interaction: Interaction, button: button):
        await self.disable_buttons(interaction, False)

    async def disable_buttons(self, interaction: Interaction, sent: bool):
        for button in self.children:
            button.disabled = True
        await interaction.response.edit_message(embed=ConfirmResponseEmbed(sent), view=self)