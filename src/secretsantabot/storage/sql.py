from sqlalchemy import URL
from sqlmodel import Session, SQLModel, create_engine, select

from secretsantabot.core.models import GuildEvent
from secretsantabot.storage.repository import EventRepository


class SQLEventRepository(EventRepository):
    """SQLModel-backed implementation of :class:`EventRepository`."""

    def __init__(self, database_str: URL) -> None:
        """Initialize the database engine, create tables, and open a session.

        :param database_str: SQLAlchemy database connection URL.
        :type database_str: URL
        """
        self.engine = create_engine(database_str, pool_pre_ping=True)
        SQLModel.metadata.create_all(self.engine)
        self.session = Session(self.engine)

    async def get(self, guild_id: int) -> GuildEvent | None:
        """Retrieve a guild's event by guild ID, or None if not found.

        :param guild_id: Discord guild ID.
        :type guild_id: int
        :return: Matching guild event, or None if not configured.
        :rtype: GuildEvent | None
        """
        statement = select(GuildEvent).where(GuildEvent.guild_id == guild_id)
        return self.session.exec(statement).first()

    async def save(self, event: GuildEvent):
        """Add or update a guild event in the session and commit the transaction.

        :param event: Guild event model to persist.
        :type event: GuildEvent
        """
        self.session.add(event)
        self.session.commit()

    async def delete(self, guild_id: int) -> None:
        """Delete a guild's event record and commit the transaction.

        :param guild_id: Discord guild ID whose event should be deleted.
        :type guild_id: int
        """
        event = self.get(guild_id)
        self.session.delete(event)
        self.session.commit()
