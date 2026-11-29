import asyncio
import json
from pathlib import Path

from secretsantabot.core.models import EventState, GuildEvent, Participant
from secretsantabot.storage.repository import EventRepository


class JsonEventRepository(EventRepository):
    def __init__(self, file_path: str | Path) -> None:
        self._path = Path(file_path)
        self._locks: dict[int, asyncio.Lock] = {}

    def _lock_for(self, guild_id: int) -> asyncio.Lock:
        if guild_id not in self._locks:
            self._locks[guild_id] = asyncio.Lock()
        return self._locks[guild_id]

    async def get(self, guild_id: int) -> GuildEvent | None:
        async with self._lock_for(guild_id):
            raw = self._read_all()
            guild_data = raw.get(str(guild_id))
            if guild_data is None:
                return None
            return self._deserialize(guild_id, guild_data)

    async def save(self, event: GuildEvent) -> None:
        async with self._lock_for(event.guild_id):
            raw = self._read_all()
            raw[str(event.guild_id)] = self._serialize(event)
            self._write_all(raw)

    async def delete(self, guild_id: int) -> None:
        async with self._lock_for(guild_id):
            raw = self._read_all()
            raw.pop(str(guild_id), None)
            self._write_all(raw)

    def _read_all(self) -> dict:
        if not self._path.exists():
            return {}
        with self._path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _write_all(self, data: dict) -> None:
        with self._path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def _serialize(self, event: GuildEvent) -> dict:
        return {
            "participant_role": event.participant_role_id,
            "channel_category": event.category_id,
            "state": event.state.name,
            "users": {
                str(uid): {
                    "channel_id": p.channel_id,
                    "request": p.request,
                    "assignment": p.recipient_id,
                    "santa": p.santa_id,
                }
                for uid, p in event.participants.items()
            },
        }

    def _deserialize(self, guild_id: int, data: dict) -> GuildEvent:
        participants = {
            int(uid): Participant(
                user_id=int(uid),
                channel_id=u["channel_id"],
                request=u.get("request"),
                recipient_id=u.get("assignment"),
                santa_id=u.get("santa"),
            )
            for uid, u in data.get("users", {}).items()
        }
        return GuildEvent(
            guild_id=guild_id,
            participant_role_id=data["participant_role"],
            category_id=data.get("channel_category"),
            state=EventState[data.get("state", "REGISTRATION_OPEN")],
            participants=participants,
        )
