import logging
from logging.handlers import TimedRotatingFileHandler

import discord
import discord.ext

from secretsantabot.bot import SantaBot
from secretsantabot.config import BotConfig
from secretsantabot.storage.sql import SQLEventRepository

INTENTS = discord.Intents.default()

ENABLED_COGS = ["error_handler", "event_management", "communication", "registration"]


def main() -> None:
    """Load configuration, initialize logging and storage, and start the bot."""
    config = BotConfig.from_env()

    discord.VoiceClient.warn_nacl = False

    disc_logger = logging.getLogger("discord")
    bot_logger = logging.getLogger("discord.bot")

    disc_logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)-8s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = TimedRotatingFileHandler(
        filename="/app/data/logs/bot.log", encoding="utf-8", when="W6"
    )
    file_handler.setFormatter(formatter)

    disc_logger.addHandler(file_handler)

    repository = SQLEventRepository(config.db_url)
    
    if config.debug:
        ENABLED_COGS.append("debug")

    bot = SantaBot(bot_logger, ENABLED_COGS, INTENTS, repository, config.debug_guild_id)

    bot.run(config.bot_token)
