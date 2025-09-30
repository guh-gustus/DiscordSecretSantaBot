import logging

import discord
from discord.ext import commands

import cogs.cog_base as cog_base
from cogs.cog_base import SantaCog

class Debug(SantaCog, name="debug"):
    """
    Cog for managing debug commands.
    
    :cvar DEBUG_GUILD: The Discord guild object used for debugging and command 
        synchronization.
    :vartype DEBUG_GUILD: discord.Object
    """
    
    DEBUG_GUILD = discord.Object(1237132172771594310)

    @commands.command()
    async def sync(self, ctx:commands.Context) -> None:
        """A prefix command that updates & syncs commands from the bot tree to DEBUG_GUILD

        :param ctx: The context in which the command was invoked.
        :type ctx: commands.Context
        """        """"""
        if commands.is_owner():
            try:
                self.bot.LOGGER.info("Starting Sync...")
                self.bot.tree.clear_commands(guild=self.DEBUG_GUILD)
                self.bot.tree.copy_global_to(guild=self.DEBUG_GUILD)
                await self.bot.tree.sync(guild=self.DEBUG_GUILD)
                await cog_base.log_and_respond(self.bot, ctx,
                                               message="Sync completed successfully!",
                                               level=logging.INFO,
                                               ephemeral=True)
            except Exception as e:
                await cog_base.log_and_respond(self.bot, ctx,
                                               message=f"Sync unsuccessful: {e}",
                                               level=logging.WARNING,
                                               ephemeral=True)
        else:
            self.bot.LOGGER.info(f"Non-Owner {ctx.author} tried to sync.")
            await ctx.send('You must be the owner to use this command!')

async def setup(bot) -> None:
    await bot.add_cog(Debug(bot))