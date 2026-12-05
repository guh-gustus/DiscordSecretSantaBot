import logging
import platform
from typing import override

import discord
import discord.ext
from discord.ext import commands

from secretsantabot.storage.repository import EventRepository


class SantaBot(commands.Bot):
    """A bot designed to host 'Secret Santa' Style events, or any sort of exchange
    where exactly one unique user needs to be matched with exactly one other unique user."""

    def __init__(
        self,
        logger: logging.Logger,
        enabled_cogs: list[str],
        intents: discord.Intents,
        repository: EventRepository,
        debug_guild_id: int|None = None
    ) -> None:
        """_summary_

        :param logger: The logger in which messages will be logged to
        :type logger: logging.Logger
        :param data_path: The path to a json data file.
        :type data_path: str
        :param enabled_cogs: A list of the names of cogs to be enabled & utilized.
        :type enabled_cogs: list[str]
        """
        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=intents,
            help_command=None,
        )

        self.logger = logger
        self.enabled_cogs = enabled_cogs
        self.repository = repository
        self.debug_guild_id = debug_guild_id

    @override
    async def setup_hook(self) -> None:
        """
        A helper function to cogs & sets up hook. Also logs info about the bot.
        """
        await self.load_cogs()
        self.logger.info(f"Logged in as: {self.user.name}")
        self.logger.info(
            f"Using (Python {platform.python_version()}), (Discord.py {discord.__version__})"
        )

    async def load_cogs(self) -> None:
        """
        A helper function to cogs
        """
        if self.debug_guild_id == None and "debug" in self.enabled_cogs:
            self.logger.warning("Debug is enabled, but no Debug Guild ID. If this is unexpected, ensure you entered a valid guild id")
        
        for cog in self.enabled_cogs:
            try:
                await self.load_extension(f"secretsantabot.cogs.{cog}")
                self.logger.info(f"{cog} cog loaded")
            except Exception as e:
                self.logger.warning(f"{cog} could not be loaded. {e}")
