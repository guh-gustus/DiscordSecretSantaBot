from sqlalchemy import URL
from sqlmodel import Session, SQLModel, create_engine, select

from secretsantabot.core.models import GuildEvent
from secretsantabot.storage.repository import EventRepository


class SQLEventRepository(EventRepository):
    def __init__(self, database_str: URL) -> None:
        self.engine = create_engine(database_str, pool_pre_ping=True)
        SQLModel.metadata.create_all(self.engine)
        self.session = Session(self.engine)

    async def get(self, guild_id: int) -> GuildEvent | None:
        statement = select(GuildEvent).where(GuildEvent.guild_id == guild_id)
        return self.session.exec(statement).first()

    async def save(self, event: GuildEvent):
        self.session.add(event)
        self.session.commit()

    async def delete(self, guild_id: int) -> None:
        event = self.get(guild_id)
        self.session.delete(event)
        self.session.commit()
