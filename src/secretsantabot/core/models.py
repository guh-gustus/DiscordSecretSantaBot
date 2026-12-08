from datetime import datetime
from enum import Enum, auto

from sqlalchemy.orm import attribute_keyed_dict, relationship
from sqlmodel import BigInteger, Field, Relationship, SQLModel


class EventState(Enum):
    """Lifecycle states for a guild's Secret Santa event."""

    REGISTRATION_OPEN = auto()
    ACTIVE = auto()

class GuildEvent(SQLModel, table=True):
    """Database model storing a Discord guild's Secret Santa event configuration and participants."""

    guild_id: int = Field(primary_key=True, sa_type=BigInteger)
    participant_role_id: int = Field(sa_type=BigInteger)
    category_id: int | None = Field(sa_type=BigInteger, nullable=True)
    announcement_channel_id: int | None = Field(sa_type=BigInteger)
    state: EventState = EventState.REGISTRATION_OPEN
    start: datetime | None = None
    end: datetime | None = None

    participants: dict[int, "Participant"] = Relationship(
        sa_relationship=relationship(
            "Participant",
            back_populates="event",
            collection_class=attribute_keyed_dict("user_id"),
            cascade="all, delete-orphan",
        )
    )


class Participant(SQLModel, table=True):
    """Database model representing a registered Secret Santa participant within a guild."""

    guild_id: int = Field(
        foreign_key="guildevent.guild_id", primary_key=True, sa_type=BigInteger
    )
    user_id: int = Field(primary_key=True, sa_type=BigInteger)

    channel_id: int = Field(sa_type=BigInteger)
    request: str | None = None
    recipient_id: int | None = Field(sa_type=BigInteger, nullable=True)
    santa_id: int | None = Field(sa_type=BigInteger, nullable=True)

    event: GuildEvent = Relationship(back_populates="participants")
