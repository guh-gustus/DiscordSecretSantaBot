import discord
from discord import app_commands
from discord.ext import commands
from discord.ext.commands import Context, hybrid_command

from discordsecretsantabot.exceptions import (
    MissingAssignment,
    ParticipantRoleCheckFailure,
)
from discordsecretsantabot.ui.embeds import (
    AskConfirmationEmbed,
    ConfirmationView,
    ConfirmResponseEmbed,
    ReponseEmbed,
    RequestEmbed,
    SeeRequestEmbed,
)

from .cog_base import DataCog, has_participant_role


class Participants(DataCog, name="participants"):
    """A cog that handles utility commands for participants, namemly managing & viewing gift requests"""

    @hybrid_command(name="request", description="Submit your request for your secret santa.")
    @has_participant_role()
    async def request(self, ctx: Context, request: str) -> None:
        """
        A command which prompts a user for their request, and saves it to a file

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :param request: The user's request
        :type request: str
        :raises discord.ext.commands.UserInputError: If request is over 1000 characters long.
        """
        
        
        if len(request) > 1000:
            raise discord.ext.commands.UserInputError(f"Your request was too long ({len(request)}/1000 Characters). Keep under the maximum of 1000 characters.")
        data = self.load_data()
        data[str(ctx.guild.id)]['users'][str(ctx.author.id)]['request'] = request
        self.dump_data(data)
        await ctx.send(embed=RequestEmbed(request), ephemeral=True)

    @hybrid_command(name="see_request", description="See what your assignment has requested..")
    @has_participant_role()
    async def see_request(self, ctx: Context) -> None:
        """
        A command which shows the user their assignment's request as is currently saved

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :raises MissingAssignment: If the user does not have an 'assignment' attribute saved.
        """
        
        data = self.load_data()
        assignment = str(data[str(ctx.guild.id)]['users'][str(ctx.author.id)]['assignment'])
        if assignment is None:
            raise MissingAssignment("You have not been given an assignment yet!")
        else:
            await ctx.send(embed=SeeRequestEmbed(assignment=data[str(ctx.guild.id)]['users'][assignment]),
                           ephemeral=True)

    @hybrid_command(name="ask", description="anonymously ask your recipient a question")
    @has_participant_role()
    async def ask(self, ctx: Context, question: str):
        """
        A command which shows the user their assignment's request as is currently saved

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :raises MissingAssignment: If the user does not have an 'assignment' attribute saved.
        """

        data = self.load_data()
        assignment = str(data[str(ctx.guild.id)]['users'][str(ctx.author.id)]['assignment'])
        if assignment is None:
            raise MissingAssignment("You have not been given an assignment yet!")

        await ctx.send(embed=AskConfirmationEmbed(question), 
                       view=ConfirmationView(question,
                                             data[str(ctx.guild.id)]['users'][assignment]),
                       ephemeral=True)
    
    @hybrid_command(name="respond", description="Respond to your Secret Santa's Question")
    @has_participant_role()
    async def respond(self, ctx: Context, response: str):
        """
        A command which shows the user their assignment's request as is currently saved

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :raises MissingAssignment: If the user does not have an 'assignment' attribute saved.
        """

        data = self.load_data()
        secret_santa = str(data[str(ctx.guild.id)]['users'][str(ctx.author.id)]['santa'])
        if secret_santa is None:
            raise MissingAssignment("You have not been given a santa yet!")

        santa_dict = data[str(ctx.guild.id)]['users'][secret_santa]
        channel = ctx.guild.get_channel(santa_dict['channel_id'])

        await channel.send(embed=ReponseEmbed(response, santa_dict))
        await ctx.send(embed=ConfirmResponseEmbed(True), ephemeral=True)

async def setup(bot) -> None:
    await bot.add_cog(Participants(bot))