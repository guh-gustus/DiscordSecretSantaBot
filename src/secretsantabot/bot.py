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
        """Initialize the Secret Santa bot instance.

        :param logger: The logger used to record bot status and diagnostic messages.
        :type logger: logging.Logger
        :param enabled_cogs: Names of cog modules under ``secretsantabot.cogs`` to load at startup.
        :type enabled_cogs: list[str]
        :param intents: Discord gateway intents configured for the bot.
        :type intents: discord.Intents
        :param repository: Repository used to persist and retrieve guild event data.
        :type repository: EventRepository
        :param debug_guild_id: Optional guild ID for syncing commands in debug mode, defaults to None.
        :type debug_guild_id: int | None, optional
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
        """Load enabled cogs and log bot, Python, and discord.py startup information."""
        await self.load_cogs()
        self.logger.info(f"Logged in as: {self.user.name}")
        self.logger.info(
            f"Using (Python {platform.python_version()}), (Discord.py {discord.__version__})"
        )

    async def load_cogs(self) -> None:
        """Load each cog listed in ``self.enabled_cogs`` and warn if debug mode lacks a guild ID."""
        if self.debug_guild_id == None and "debug" in self.enabled_cogs:
            self.logger.warning("Debug is enabled, but no Debug Guild ID. If this is unexpected, ensure you entered a valid guild id")
        
        for cog in self.enabled_cogs:
            try:
                await self.load_extension(f"secretsantabot.cogs.{cog}")
                self.logger.info(f"{cog} cog loaded")
            except Exception as e:
                self.logger.warning(f"{cog} could not be loaded. {e}")
