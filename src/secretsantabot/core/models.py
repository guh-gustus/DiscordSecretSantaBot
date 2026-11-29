from dataclasses import dataclass, field
from enum import Enum, auto


class EventState(Enum):
    UNCONFIGURED = auto()
    REGISTRATION_OPEN = auto()
    ACTIVE = auto()
    COMPLETED = auto()

@dataclass
class Participant:
    user_id: int
    channel_id: int
    request: str | None = None
    recipient_id: int | None = None
    santa_id: int | None = None

@dataclass
class GuildEvent:
    guild_id: int
    participant_role_id: int
    category_id: int | None = None
    state: EventState = EventState.REGISTRATION_OPEN
    participants: dict[int, Participant] = field(default_factory=dict)