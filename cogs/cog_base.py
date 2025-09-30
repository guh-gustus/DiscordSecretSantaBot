import json
import logging
from os import PathLike

from discord.app_commands import check
from discord import Interaction
from discord.ext.commands import (
    Cog,
    Context,
    MissingRole
)

from bot import SantaBot
from exceptions import ParticipantRoleCheckFailure

class SantaCog(Cog):
    """A base class for cogs that includes an init function"""

    def __init__(self, bot: SantaBot) -> None:
        """
        Initalizes a santa cog.

        :param bot: The bot in which this cog belongs to.
        :type bot: SantaBot
        """
        self.bot = bot
        
    async def log_and_respond(bot: SantaBot, ctx: Context, message: str, level: int=logging.DEBUG, ephemeral=False) -> None:
        """
        Responds to command user with a message, and logs that same message

        :param bot: The bot in which this cog belongs to.
        :type bot: SantaBot
        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :param message: The message to be sent to user & logged
        :type message: str
        :param level: the level in which the message will be logged, defaults to logging.DEBUG
        :type level: int, optional
        :param ephemeral: whether or not the message to the user is ephemeral, defaults to False
        :type ephemeral: bool, optional
        """
        await ctx.reply(message,
                ephemeral=ephemeral)
        bot.LOGGER.log(level=level,
                    msg=message)
        return

    def has_participant_role() -> check:
        """
        A decorator that checks if the runner of a command has the participant role for their guild

        :raises MissingRole: If the guild has not configured a participant role.
        :raises ParticipantRoleCheckFailure: If the runner of the command does not have the paticipant role for their guild,
            but the role exists.
        :rtype: check
        """        """"""
        async def predicate(interaction: Interaction):
            """
            Checks if the runner of a command has the participant role for their guild.

            :param interaction: The interaction in which the command was invoked.
            :type interaction: Interaction
            :raises MissingRole: If the guild has not configured a participant role.
            :raises ParticipantRoleCheckFailure: If the runner of the command does not have the paticipant role for their guild,
            """
            data = DataCog.static_load_data(interaction.client.DATA_PATH)

            try:
                participant_role = interaction.guild.get_role(data[str(interaction.guild_id)]['participant_role'])
                if participant_role not in interaction.user.roles:
                    raise MissingRole(participant_role.name)
            except KeyError as e:
                raise ParticipantRoleCheckFailure(interaction.guild.id) from e
            else:
                return True

        return check(predicate)


class DataCog(SantaCog):
    """A base class for cogs that manage data"""

    @staticmethod
    def static_load_data(data_path: str|PathLike) -> dict:
        """Loads a dictionary from a path to a json file.

        :param data_path: Path to a JSON file
        :type data_path: str | PathLike
        :return: A dictionary representation of a json file
        :rtype: dict
        """        


        with open(data_path, "r") as read_file:
            return json.load(read_file)

    def load_data(self) -> dict:
        """
        Loads a dictionary from the bots data json file.

        :return: A dictionary representation of a json file
        :rtype: dict
        """
        return self.static_load_data(self.bot.DATA_PATH)

    def dump_data(self, data: dict) -> None:
        """
        Dumps a dictionary to the SantaBot's data file

        :param data: The data to be dumped to the bot's data file
        :type data: dict
        :rtype: None
        """
        with open(self.bot.DATA_PATH, "w") as write_file:
            return json.dump(data, write_file, indent=4)