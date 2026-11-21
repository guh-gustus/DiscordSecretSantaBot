from discord.app_commands import CheckFailure
from discord.ext.commands import CommandError


class ParticipantRoleCheckFailure(CheckFailure):
    """
    An exception for when a guild has not configured a patricipant role.
    """
    def __init__(self, guild_id: int, message: str = ""):
        """
        Initalizes an exception

        :param guild_id: The guild in which a command failed, because it had not configured
            a participant role
        :type guild_id: int
        :param message: The message given alongside the exception, defaults to an empty string ("")
        :type message: str, optional
        """
        super().__init__(f"Guild {guild_id} has not configured a participant role. {message}".rstrip())
        self.guild_id = guild_id

class MissingAssignment(CommandError):
    """An exception for when a user does not have an assigned user."""

class RegistrationError(CommandError):
    """An exception for when a user tries to (unregister) with the incorrect conditions for (un)registration."""