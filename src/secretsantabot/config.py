import os
from dataclasses import dataclass

from sqlalchemy import URL


@dataclass(frozen=True)
class BotConfig:
    bot_token: str
    db_url:URL

    @classmethod
    def from_env(cls) -> "BotConfig":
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
            
        return cls(
            bot_token=token,
            db_url=url
        )
        