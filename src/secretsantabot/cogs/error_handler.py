import discord
from discord.ext import commands
from discord.ext.commands import (
    HybridCommandError,
    MissingPermissions,
    MissingRole,
    UserInputError,
)

from discordsecretsantabot.exceptions import (
    MissingAssignment,
    ParticipantRoleCheckFailure,
)
from discordsecretsantabot.ui.embeds import ErrorEmbed

from .cog_base import SantaCog


class ErrorHandler(SantaCog, name="error_handler"):
    """A cog that catches and handles errors from Hybrid Commands"""

    @commands.Cog.listener()
    async def on_command_error(self, ctx: discord.ext.commands.Context, err: HybridCommandError):
        """
        A listener that handles errors raised during command execution in Discord bot commands.
            - Sends an error embed message to the user if the error is related to missing permissions, missing roles, user input errors, or missing assignments.
            - If the error is a HybridCommandError and its original cause is a ParticipantRoleCheckFailure, notifies the user about missing participant role configuration.
            - Logs other HybridCommandError exceptions for further inspection.

        :param ctx: The context in which the command was invoked.
        :type ctx: discord.ext.commands.Context
        :param err: The error that was raised during command execution.
        :type err: HybridCommandError
        """


        if (isinstance(err, MissingPermissions)
        or isinstance(err, MissingRole)
        or isinstance(err, UserInputError)
        or isinstance(err, MissingAssignment)):
            await ctx.send(
                embed=ErrorEmbed(err),
                ephemeral=True
            )
        elif isinstance(err, HybridCommandError):
            if isinstance(err.original, ParticipantRoleCheckFailure):
                await ctx.send(
                        "Signup failed: your server hasn't configured the participant role.",
                        ephemeral=True
                    )
            else:
                self.bot.LOGGER.error(err)


async def setup(bot):
    await bot.add_cog(ErrorHandler(bot))