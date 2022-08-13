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
        activity = discord.Game(name = f"b.help | {invite_link}")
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
            title="Random Pic Bot | Help",
            color=0x7FFFD4
            )

        embed.add_field(
            name = "About this bot:",
            value = "Random Pic Bot is the all-in-one bot for requesting any picture you desire! " \
                    "Simply enter anything you would like a picture of and Random Pic Bot will reply with a picture of your request. Enjoy!",
            inline = False
        )

        embed.add_field(
            name = "Commands List",
            value = "`b.commands` > Returns the list of Random Pictures Bot's commands!" \
                    "\nAliases: `b.command`, `b.c`",
            inline = False
        )

        embed.add_field(
            name = "Bot Invite Link",
            value = "`b.invite` > Returns the bot's invite link" \
                    "\nAliases: `b.i`",
            inline = False
        )
        
        image = "https://img.freepik.com/premium-vector/sakura-flowers-background-cherry-blossom-isolated-white-background_38668-274.jpg?w=996"
        embed.set_thumbnail(url=image)
        embed.set_footer(text="By Ryxn <3")

        await ctx.send(embed=embed)
    

    @commands.command(aliases=['i'])
    async def invite(self, ctx):

        invite_link = database["invite_link"]
        message = "Invite Random Picture Bot to your own server using this link!" \
                  f"\n> {invite_link}"
                  
        await ctx.send(message)

    @commands.command(aliases=['command', 'c'])
    async def commands(self, ctx):

        embed = discord.Embed(
            title="Commands List",
            color=0x40E0D0
            )

        embed.add_field(
            name = "`b.help`",
            value = "> Returns the help prompt." \
                    "\n> **Aliases:** `b.h`",
            inline = False
        )

        embed.add_field(
            name = "`b.randompic (pic_req)`",
            value = "> Returns the a random picture of your request!" \
                    "\n> **Aliases:** `b.randpic`, `b.rp`",
            inline = False
        )

        embed.add_field(
            name = "`b.add (pic_name) (link)`",
            value = "> Use this command to add pictures to the bot's online database!" \
                    "\n> **Aliases:** `b.a`",
            inline = False
        )

        embed.add_field(
            name = "`b.remove (pic_name) (link)`",
            value = "> Use this command to remove a picture from the bot's online database!" \
                    "\n> **Aliases:** `b.r`",
            inline = False
        )

        embed.add_field(
            name = "`b.list`",
            value = "> Returns the list of pictures on the bot's online database!" \
                    "\n> **Aliases:** `b.l`",
            inline = False
        )

        embed.add_field(
            name = "`b.picture (pic_name)`",
            value = "> Returns the requested picture from the bot's online database!" \
                    "\n> **Aliases:** `b.p`",
            inline = False
        )
        embed.add_field(
            name = "`b.invite`",
            value = "> Returns the invite link for Random Picture Bot!" \
                    "\n> **Aliases:** `b.i`",
            inline = False
        )

        await ctx.send(embed=embed)
            

def setup(client):
    client.add_cog(General(client))