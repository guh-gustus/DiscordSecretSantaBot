import random

import discord
from discord.ext import commands
from discord.ext.commands import hybrid_command

from discordsecretsantabot.ui.embeds import (
    AllAssignmentsListEmbed,
    AssignmentEmbed,
    TestPingsEmbed,
)

from .cog_base import DataCog


class Hosts(DataCog, name="hosts"):
    """
    A cog that manages commands for event hosts, including 
    configuring participant roles and channel categories, testing private channel pings, and creating Secret Santa assignments.
    """


    @hybrid_command(name="setup_secret_santa", description="Set the role assigned to participants & optionally, " 
                                                             "the category for private channels.")
    @commands.has_permissions(manage_roles=True)
    async def secret_santa_config(self, ctx: discord.ext.commands.Context, role: discord.Role, channel_category: discord.CategoryChannel|None = None) -> None:
        """
        A hybrid command used to configure & prepare the bot for the server

        :param ctx: The context in which the command was invoked
        :type ctx: discord.ext.commands.Context
        :param role: The role which will be given to future 'participants'
        :type role: discord.Role
        :param channel_category: The channel category in which participants' private channels will be created, defaults to None
        :type channel_category: discord.CategoryChannel | None, optional
        :return: None
        """


        guild_key = str(ctx.guild.id)

        data = self.load_data()

        if not guild_key in data:
            data[guild_key] = {}

        data[guild_key]["participant_role"] = role.id
        data[guild_key]['channel_category'] =  None if channel_category is None else channel_category.id

        if not 'users' in data[guild_key]:
            data[guild_key]['users'] = {}

        self.dump_data(data)

        self.bot.LOGGER.info(f"Guild {ctx.guild.id}, Participant Role Set and Saved: {role.id}")
        if channel_category is not None:
            self.bot.LOGGER.info(f"Guild {ctx.guild.id}, Channel Category Set and Saved: {channel_category.id}")
        channel_cat_reply = "" if channel_category is None else f"\nChannel Category Set: {channel_category.name}"
        await ctx.reply(f"Participant Role Set: {role.mention}" + channel_cat_reply, ephemeral=True)
        self.bot.LOGGER.info(f"New Guild ({ctx.guild.id}) saved to data.json")

    @hybrid_command(name="test_pings", description="Pings each owner of a private channel for testing.")
    @commands.has_permissions(manage_roles=True)
    async def test_pings(self, ctx: discord.ext.commands.Context) -> None:
        """
        A command which attempts to ping all participants in their private channels, and reports all succeses and failures.

        :param ctx: The context in which the command was invoked
        :type ctx: discord.ext.commands.Context
        """
        data = self.load_data()
        final_desc = ""
        all_pings_worked = True
        for user_id in data[str(ctx.guild.id)]['users']:
            try:
                user = data[str(ctx.guild.id)]['users'][user_id]
                channel = ctx.guild.get_channel(user['channel_id'])
                await channel.send(f"Hey {user['mention']}! If you're reading this test message, "
                                "then everything is ready to go for the event!")
            except AttributeError as err:
                all_pings_worked = False
                if str(err) == "'NoneType' object has no attribute 'send'":
                    final_desc += f"{user['mention']} :x:: ***Private Channel Does Not Exist.** Withdraw then sign up again.*\n"
            except Exception as err:
                all_pings_worked = False
                final_desc += f"{user['mention']} :x:\n"
                self.bot.LOGGER.error(err)
            else:
                final_desc += f"{user['mention']} :white_check_mark:\n"
        await ctx.reply(embed=TestPingsEmbed(desc=final_desc.rstrip(), 
                                             all_pings_worked=all_pings_worked))


    @hybrid_command(name="create_assignments", description="Assigns every participant a secret santa, and alerts them in their private channel.")
    @commands.has_permissions(manage_roles=True)
    async def create_assignments(self, ctx: discord.ext.commands.Context, show_assignments: bool = True, private_response: bool = True) -> None:
        """
        A command which assigns every participant a secret santa, sends 
        them an embed in their private channel. Then optionally responds
        to the context with a summary.

        :param ctx: The context in which the command was invoked
        :type ctx: discord.ext.commands.Context
        :param show_assignments: Whether or not the response shows users' assignments, defaults to True
        :type show_assignments: bool, optional
        :param private_response: Whether or not the response is ephemeral assignments defaults to True
        :type private_response: bool, optional
        """
        data = self.load_data()

        all_participants: list[str] = list(data[str(ctx.guild.id)]['users'].keys())
        random.shuffle(all_participants)
        all_assignments: dict[str, str] = {}

        for i in range(len(all_participants)):
            current = data[str(ctx.guild.id)]['users'][all_participants[i]]
            current['assignment'] = all_participants[(i+1)%len(all_participants)]
            data[str(ctx.guild.id)]['users'][current['assignment']]['santa'] = all_participants[i]
            assignment = data[str(ctx.guild.id)]['users'][current['assignment']]

            channel = ctx.guild.get_channel(current['channel_id'])
            all_assignments[current['mention']] = assignment['mention']
            await channel.send(embed=AssignmentEmbed(assignment))

        if show_assignments:
            await ctx.reply(embed=AllAssignmentsListEmbed(all_assignments), ephemeral=private_response)
        else:
            await ctx.reply(embed=AllAssignmentsListEmbed(), ephemeral=private_response)

        self.dump_data(data)

async def setup(bot) -> None:
    await bot.add_cog(Hosts(bot))