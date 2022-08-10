import discord
from discord.ext import commands
from loguru import logger
import json

with open('data/database.json') as d:
    database = json.load(d)


class General(commands.Cog):
        
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_ready(self):
        invite_link = database["invite_link"]
        activity = discord.Game(name=f"b.help | {invite_link}")
        await self.client.change_presence(status=discord.Status.online, activity=activity)
        logger.info("Random Pic Bot is ready.")

    @commands.command()
    async def hi(self, ctx):
        if ctx.author != self.client.get_user(367469641150365702):
            return
        await ctx.send('Heya!')
        
    @commands.command(aliases=['h'])
    async def help(self, ctx):

        embed = discord.Embed(
            title="How to use Random Pic Bot",
            color=0x40826D
            )

        embed.add_field(
            name = "About this bot:",
            value = "Random Pic Bot is the all-in-one bot for requesting any picture you desire! " \
                    "Simply enter anything you would like a picture of and Random Pic Bot will reply with a picture of your request. Enjoy!",
            inline = False
        )

        embed.add_field(
            name = "Command: `b.randompic (pic_name)",
            value = "Enter what you would like a picture of after the command." \
                    "This can be anything from your favorite animals to any place in the world." \
                    "\nAliases: `b.randpic`, `b.rp`",
            inline = False
        )

        embed.add_field(
            name = "Example Commands:",
            value = "b.randompic dog" \
                    "\nb.randpic dog" \
                    "\nb.rp dog",
            inline = False
        )

        embed.add_field(
            name = "Other Commands:",
            value = "`b.help` or `b.h` > Sends this message." \
                    "\n`b.invite` > Sends the invite link for Random Picture Bot!",
            inline = False
        )

        invite_link = database["invite_link"]
        embed.set_footer(
            text=f"Invite the Random Picture Bot using this link! > {invite_link}"
            )

        await ctx.send(embed=embed)
    

    @commands.command(aliases=['i'])
    async def invite(self, ctx):
        invite_link = database["invite_link"]
        message = "Invite Random Picture Bot to your own server using this link!" \
                  f"\n{invite_link}"
        await ctx.send(message)


def setup(client):
    client.add_cog(General(client))