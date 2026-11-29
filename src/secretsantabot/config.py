# src/secret_santa_bot/config.py
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class BotConfig:
    bot_token: str
    data_path: str = "data.json"
    debug_guild_id: int | None = None

    @classmethod
    def from_env(cls) -> "BotConfig":
        token = os.environ.get("BOT_TOKEN")
        if not token:
            raise RuntimeError("BOT_TOKEN environment variable is required.")
        raw_guild = os.environ.get("DEBUG_GUILD_ID")
        return cls(
            bot_token=token,
            data_path=os.environ.get("DATA_PATH", "data.json"),
            debug_guild_id=int(raw_guild) if raw_guild else None,
        )