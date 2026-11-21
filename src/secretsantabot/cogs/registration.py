import discord
from discord import app_commands
from discord.ext.commands import Context, hybrid_command

from discordsecretsantabot.exceptions import ParticipantRoleCheckFailure
from discordsecretsantabot.ui.embeds import SignUpEmbed, WithdrawEmbed

from .cog_base import DataCog


class Registration(DataCog, name="registration"):
    """A cog that handles commands related to registration for a secret santa event"""

    @staticmethod
    def check_participant_role_exists():
        """
        A decorator that checks if the guild has configured a participant role
        
        :raises ParticipantRoleCheckFailure: if the guild has not configured a participant role
        """
        async def predicate(interaction: discord.Interaction):
            """
            Checks if the guild has configured a participant role 

            :param interaction: The interaction where the command was invoked.
            :type interaction: discord.Interaction
            :raises ParticipantRoleCheckFailure: if the guild has not configured a participant role
            """
            data = DataCog.static_load_data(interaction.client.DATA_PATH)
            if not (str(interaction.guild_id) in data
                and data[str(interaction.guild_id)] is not None):
                raise ParticipantRoleCheckFailure(interaction.guild_id)

            return True

        return app_commands.check(predicate)

    @staticmethod
    async def create_participant_channel(user: discord.User | discord.Member,
                                         guild: discord.Guild,
                                         channel_category: discord.CategoryChannel|None) -> discord.TextChannel:
        """
        A helper method which creates a private text channel for a participant

        :param user: The user in which the channel is being created for
        :type user: discord.User | discord.Member
        :param guild: The guild in which the channel is being created in
        :type guild: discord.Guild
        :param channel_category: The category in which the channel is being created in, or no channel
        :type channel_category: discord.CategoryChannel | None
        :return: The private text channel
        :rtype: discord.TextChannel
        """


        # Periods are not allowed in channel names, but a similar looking character (One Dot Leader or U+2024) is.
        channel_name = user.name.replace(".", '\u2024')
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True)
        }

        return await guild.create_text_channel(channel_name, overwrites=overwrites, category=channel_category)

    @hybrid_command(name="signup", description="Sign up for the next event.")
    @check_participant_role_exists()
    async def signup(self, ctx: Context) -> None:
        """
        A command which gives the user the participant role, and creates their private channel

        :param ctx: The context in which the command was invoked.
        :type ctx: Context
        :raises discord.ext.commands.UserInputError: If the user already has the participant role
        """


        self.bot.LOGGER.debug(f"User {ctx.author.id} attempting to signup")
        user = ctx.author

        data = self.load_data()

        role = ctx.guild.get_role(data[str(ctx.guild.id)]['participant_role'])
        if role in user.roles:
            raise discord.ext.commands.UserInputError("You're already signed up! If you no longer wish "
                                                      "to participate, use the 'withdraw' command!")
        else:
            await user.add_roles(role)

            channel_category = ctx.guild.get_channel(data[str(ctx.guild.id)]['channel_category'])

            channel = await self.create_participant_channel(ctx.author, ctx.guild, channel_category)

            data[str(ctx.guild.id)]['users'][str(user.id)] = {}
            data[str(ctx.guild.id)]['users'][str(user.id)]['channel_id'] = channel.id
            data[str(ctx.guild.id)]['users'][str(user.id)]['mention'] = user.mention
            data[str(ctx.guild.id)]['users'][str(user.id)]['pfp_url'] = user.avatar.url
            data[str(ctx.guild.id)]['users'][str(user.id)]['request'] = None
            data[str(ctx.guild.id)]['users'][str(user.id)]['assignment'] = None

            self.dump_data(data)

            await ctx.send(
                embed=SignUpEmbed(channel.jump_url),
                ephemeral=True)

    @hybrid_command(name="withdraw", description="Withdraw from the next event.")
    @check_participant_role_exists()
    async def withdraw(self, ctx: Context) -> None:
        """
        Removes the participant role from the user, if they have it, and deletes their private channel, if it exists.

        :param ctx: The context in which the command was invoked
        :type ctx: Context
        :raises discord.ext.commands.UserInputError: If the user does not have the participant role, and their UID is not saved
        """
        self.bot.LOGGER.debug(f"User {ctx.author.id} attempting to withdraw")
        user = ctx.author

        data = self.load_data()

        role = ctx.guild.get_role(data[str(ctx.guild.id)]['participant_role'])
        if role not in user.roles and not str(user.id) in data[str(ctx.guild.id)]['users']:
            raise discord.ext.commands.UserInputError("You're not signed up! "
                                                      "If you wish to participate, use the `signup` command!")
        else:
            await user.remove_roles(role)
            if str(user.id) not in data[str(ctx.guild.id)]['users']:
                await ctx.send(
                embed=WithdrawEmbed(),
                ephemeral=True)
                return

            channel = ctx.guild.get_channel(data[str(ctx.guild.id)]['users'][str(user.id)]['channel_id'])

            # if channel is not None:
            await channel.delete(reason="User withdrew via command.")

            data[str(ctx.guild.id)]['users'].pop(str(user.id))

            self.dump_data(data)

            await ctx.send(
                embed=WithdrawEmbed(),
                ephemeral=True)
            

async def setup(bot) -> None:
    await bot.add_cog(Registration(bot))