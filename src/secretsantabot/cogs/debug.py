from discord.ext import commands

from secretsantabot.bot import SantaBot


class Debug(commands.Cog, name="debug"):
    """Owner-only prefix commands for syncing application commands during debugging."""

    def __init__(self, bot: SantaBot) -> None:
        """Initialize the cog.

        :param bot: The bot instance this cog belongs to.
        :type bot: SantaBot
        """
        self.bot = bot

    @commands.command()
    @commands.is_owner()
    async def sync_all(self, ctx: commands.Context):
        """Sync all application commands globally and report the result.

        :param ctx: Prefix command invocation context.
        :type ctx: commands.Context
        """
        try:
            synced = await self.bot.tree.sync()
            await ctx.send(f"Synced {len(synced)} commands globally.")
        except Exception as e:
            await ctx.send(f"Sync unsuccessful: {e}")

    @commands.command()
    @commands.is_owner()
    async def sync_debug_guild(self, ctx: commands.Context):
        """Copy global application commands to the configured debug guild and sync them.

        :param ctx: Prefix command invocation context.
        :type ctx: commands.Context
        """
        if self.bot.debug_guild_id is None:
            await ctx.send("No debug guild configured.")
            return
        
        guild = self.bot.get_guild(self.bot.debug_guild_id)
        if guild is None:
            await ctx.send("Failed to retrieve debug guild")
            return
        
        try:
            self.bot.logger.info("Starting Sync...")
            self.bot.tree.clear_commands(guild=guild)
            self.bot.tree.copy_global_to(guild=guild)
            synced = await self.bot.tree.sync(guild=guild)
            await ctx.send(f"Synced {len(synced)} commands to debug guild.")        
        except Exception as e:
            await ctx.send(f"Sync unsuccessful: {e}")

async def setup(bot: SantaBot) -> None:
    """Register the Debug cog with the bot.

    :param bot: The bot instance to add the cog to.
    :type bot: SantaBot
    """
    await bot.add_cog(Debug(bot))