from dataclasses import field

from discord import (
    Embed,
    Color,
    User
)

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


    def __init__(self, assignment: dict[str, str|int]):
        """
        Initializes a formatted embed.

        :param assignment: The user's assigned user
        :type assignment: dict[str, str | int]
        """


        super().__init__(
            color=BLUE,
            title=f"Request",
            description=f"\"{assignment['request']}\""
        )
        self.set_thumbnail(url=assignment['pfp_url'])


class AssignmentEmbed(Embed):
    """An embed to announce a user's assignment"""


    def __init__(self, assignment: dict[str, str|int]):
        """
        Initializes a formatted embed.

        :param assignment: The user's assigned user
        :type assignment: dict[str, str | int]
        """


        super().__init__(
            color=GREEN,
            title="Your gift recipient is...",
            description=f"# ||{assignment['mention']}||"
        )
        self.add_field(name="They requested", value=assignment['request'], inline=True)
        self.set_thumbnail(url=assignment['pfp_url'])


class ErrorEmbed(Embed):
    """An embed for when a command had failed due to an error"""


    def __init__(self, err: Exception):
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


    def __init__(self, assignment_list: dict[str, str]|None = None):
        """
        Initializes a formatted embed.

        :param assignment_list: A key value pairing of which user was assigned to who, or nothing, defaults to None
        :type assignment_list: dict[str, str] | None, optional
        """


        final_desc = ""
        if assignment_list is not None:
            for key in assignment_list.keys():
                final_desc += f"{key} :arrow_right: {assignment_list[key]}\n"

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