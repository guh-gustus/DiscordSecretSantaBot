import discord
from discord import app_commands
from discord.ext import commands

from secretsantabot.bot import SantaBot
from secretsantabot.core.exceptions import CommandError, EventError
from secretsantabot.ui.utility_views import build_error_view


class ErrorHandler(commands.Cog, name="error_handler"):
    """Global error handler for application commands."""

    def __init__(self, bot: SantaBot) -> None:
        """Register the global application command error handler on the bot's command tree.

        :param bot: The bot instance whose command tree error handler is wrapped.
        :type bot: SantaBot
        """
        self.bot = bot
        self._old_tree_error = bot.tree.on_error
        bot.tree.on_error = self.on_app_command_error

    async def cog_unload(self) -> None:
        """Restore the previous command tree error handler when the cog is unloaded."""
        self.bot.tree.on_error = self._old_tree_error

    async def on_app_command_error(
        self,
        interaction: discord.Interaction,
        error: app_commands.AppCommandError,
    ) -> None:
        """Handle errors raised during application command invocation.

        Unwraps ``CommandInvokeError``, sends expected rule and event errors to the user
        ephemerally, and logs unexpected exceptions before sending a generic failure message.

        :param interaction: Interaction for the failed application command.
        :type interaction: discord.Interaction
        :param error: Error raised by the command tree.
        :type error: app_commands.AppCommandError
        """
        # Unwrap CommandInvokeError to expose your underlying domain exceptions
        original = getattr(error, "original", error)

        if isinstance(original, CommandError):
            # Expected rule violation (includes GuildNotConfiguredError) -> show directly to user
            await self._send_error(interaction, str(original))

        elif isinstance(original, EventError):
            # Mid-event state disruption (e.g., participant left) -> log warning + inform user
            self.bot.logger.warning(
                f"EventError in /{interaction.command.name if interaction.command else 'unknown'} "
                f"(guild={interaction.guild_id}): {original}"
            )
            await self._send_error(interaction, str(original))

        elif isinstance(error, app_commands.CheckFailure):
            # Permission or guild-only check failures from @app_commands.checks
            await self._send_error(interaction, str(error))

        else:
            # Unexpected bugs -> log full traceback, hide internals from the user
            self.bot.logger.exception(
                f"Unhandled error in /{interaction.command.name if interaction.command else 'unknown'}",
                exc_info=original,
            )
            await self._send_error(
                interaction,
                "An unexpected error occurred. Please contact a server host or try again later.",
            )

    async def _send_error(
        self, interaction: discord.Interaction, message: str
    ) -> None:
        """Send an ephemeral error view to the interaction via response or followup.

        :param interaction: Interaction to respond to.
        :type interaction: discord.Interaction
        :param message: Error message to display.
        :type message: str
        """
        view = build_error_view(message)
        if interaction.response.is_done():
            await interaction.followup.send(view=view, ephemeral=True)
        else:
            await interaction.response.send_message(view=view, ephemeral=True)


async def setup(bot: SantaBot) -> None:
    """Register the ErrorHandler cog with the bot.

    :param bot: The bot instance to add the cog to.
    :type bot: SantaBot
    """
    await bot.add_cog(ErrorHandler(bot))