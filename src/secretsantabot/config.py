import os
from dataclasses import dataclass

from sqlalchemy import URL


@dataclass(frozen=True)
class BotConfig:
    """Immutable configuration settings loaded from environment variables."""

    bot_token: str
    db_url:URL
    debug:bool
    debug_guild_id:int|None

    @classmethod
    def from_env(cls) -> "BotConfig":
        """Build a ``BotConfig`` instance from process environment variables.

        :return: Parsed bot configuration.
        :rtype: BotConfig
        :raises RuntimeError: If the ``BOT_TOKEN`` environment variable is missing or empty.
        """
        token = os.environ.get("BOT_TOKEN")
        if not token:
            raise RuntimeError("BOT_TOKEN environment variable is required.")
        
        hostname = os.getenv("DB_HOST", "db")
        user = os.getenv("DB_USER", "postgres")
        password = os.getenv("DB_PASSWORD")
        database_name = os.getenv("DB_NAME", "db")
        url = URL.create(
            drivername="postgresql+psycopg",
            username=user,
            password=password,
            host=hostname,
            port=5432,
            database=database_name,
        )
        raw_debug = os.getenv("DEBUG", "FALSE")
        debug = (raw_debug.upper() == "TRUE") or (raw_debug == "1")
        
        raw_debug_guild_id = os.getenv("DEBUG_GUILD_ID", None)
        if raw_debug_guild_id is None or not raw_debug_guild_id.isdigit():
            debug_guild_id = None
        else:
            debug_guild_id = int(raw_debug_guild_id)
        
        return cls(
            bot_token=token,
            db_url=url,
            debug=debug,
            debug_guild_id=debug_guild_id
        )
        