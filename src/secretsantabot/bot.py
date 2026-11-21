import logging
import platform
from typing import override

import discord
import discord.ext
from discord.ext import commands


class SantaBot(commands.Bot):
    """A bot designed to host 'Secret Santa' Style events, or any sort of exchange 
    where exactly one unique user needs to be matched with exactly one other unique user."""

    def __init__(self,
                 logger: logging.Logger,
                 data_path: str,
                 enabled_cogs: list[str],
                 intents: discord.Intents) -> None:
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

        self.LOGGER = logger
        self.DATA_PATH = data_path
        self.ENABLED_COGS = enabled_cogs

    @override
    async def setup_hook(self) -> None:
        """
        A helper function to cogs & sets up hook. Also logs info about the bot.
        """
        await self.load_cogs()
        self.LOGGER.info(f"Logged in as: {self.user.name}")
        self.LOGGER.info(f"Using (Python {platform.python_version()}), (Discord.py {discord.__version__})")

    async def load_cogs(self) -> None:
        """
        A helper function to cogs
        """
        for cog in self.ENABLED_COGS:
            try:
                await self.load_extension(f"discordsecretsantabot.cogs.{cog}")
                self.LOGGER.info(f"{cog} cog loaded")
            except Exception as e:
                self.LOGGER.warning(f"{cog} could not be loaded. {e}")