class CommandError(Exception):
    """Base exception for expected domain/rule violations shown to the user who ran the command."""
class EventError(Exception):
    """Exception for when something unexpected happens during an event, like a participant leaving."""

class GuildNotConfiguredError(CommandError):
    """Raised when a server tries to use event commands before setup."""

    def __init__(
        self,
        message: str = "This server hasn't set up Secret Santa yet! Ask a host to run `/setup_secret_santa`.",
    ) -> None:
        """Initialize the error with a user-facing setup message.

        :param message: Error message shown to the user.
        :type message: str, optional
        """
        super().__init__(message)
