import logging

import discord
import discord.ext

from .bot import SantaBot
from .models import BotConfig


def main() -> None:
    config = BotConfig.from_env()

    INTENTS = discord.Intents.default()

    ENABLED_COGS = [
        "debug",
        "error_handler",
        "hosts",
        "participants",
        "registration"
    ]

    discord.VoiceClient.warn_nacl = False

    disc_logger = logging.getLogger("discord")
    bot_logger = logging.getLogger("discord.bot")

    disc_logger.setLevel(logging.INFO)

    formatter = logging.Formatter(fmt="[%(asctime)s] [%(levelname)-8s] %(name)s: %(message)s",
                                  datefmt="%Y-%m-%d %H:%M:%S")

    file_handler = logging.FileHandler(filename="bot.log", encoding="utf-8", mode="a")
    file_handler.setFormatter(formatter)

    disc_logger.addHandler(file_handler)

    bot = SantaBot(bot_logger,
                   config.data_path,
                   ENABLED_COGS,
                   INTENTS)

    bot.run(config.bot_token)