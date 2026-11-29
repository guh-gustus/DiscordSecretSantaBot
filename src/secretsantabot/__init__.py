from turtle import back
from secretsantabot.storage.json import JsonEventRepository
from secretsantabot.storage.repository import EventRepository
import logging
from logging.handlers import TimedRotatingFileHandler

import discord
import discord.ext

from secretsantabot.bot import SantaBot
from secretsantabot.config import BotConfig


def main() -> None:
    config = BotConfig.from_env()

    INTENTS = discord.Intents.default()

    ENABLED_COGS = [
        "error_handler",
        "hosts",
        "communication",
        "registration"
    ]

    discord.VoiceClient.warn_nacl = False

    disc_logger = logging.getLogger("discord")
    bot_logger = logging.getLogger("discord.bot")

    disc_logger.setLevel(logging.INFO)

    formatter = logging.Formatter(fmt="[%(asctime)s] [%(levelname)-8s] %(name)s: %(message)s",
                                  datefmt="%Y-%m-%d %H:%M:%S")

    file_handler = TimedRotatingFileHandler(filename="/app/data/logs/bot.log", encoding="utf-8", when="W6")
    file_handler.setFormatter(formatter)

    disc_logger.addHandler(file_handler)

    repository = JsonEventRepository("/app/data/storage/data.json")

    bot = SantaBot(bot_logger,
                   ENABLED_COGS,
                   INTENTS,
                   repository)

    bot.run(config.bot_token)