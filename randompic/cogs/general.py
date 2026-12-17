from __future__ import annotations

from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from ..ui import TEAL

if TYPE_CHECKING:
    from ..bot import RandomPicBot

# Every reply is an interaction response, so the bot needs almost no permissions.
INVITE_PERMISSIONS = discord.Permissions(send_messages=True, embed_links=True)

COMMANDS_HELP = [
    ("/randompicture `query`", "A random photo of anything from Unsplash. Ex: `/randompicture dog`"),
    ("/picture `name`", "A random picture from this server's saved collection. Ex: `/picture akali`"),
    ("/add `name` `url`", "Save a picture link to this server's collection."),
    ("/remove `name` `picture`", "Remove a saved picture (yours, or any if you can Manage Server)."),
    ("/list", "Every topic saved in this server's collection."),
    ("/invite", "Add Random Picture Bot to your own server."),
    ("/ping", "Check the bot's response time."),
]


def invite_url(application_id: int) -> str:
    return discord.utils.oauth_url(
        application_id,
        permissions=INVITE_PERMISSIONS,
        scopes=("bot", "applications.commands"),
    )


class General(commands.Cog):
    def __init__(self, bot: RandomPicBot) -> None:
        self.bot = bot

    @app_commands.command(name="help", description="What Random Picture Bot can do")
    async def help(self, interaction: discord.Interaction) -> None:
        embed = discord.Embed(
            title="Random Picture Bot",
            description=(
                "Ask for a picture of anything and get one back. Search millions of photos "
                "on Unsplash, or build your server's own collection of saved pictures."
            ),
            color=TEAL,
        )
        for name, value in COMMANDS_HELP:
            embed.add_field(name=name, value=value, inline=False)
        if self.bot.user:
            embed.set_thumbnail(url=self.bot.user.display_avatar.url)
        embed.set_footer(text="By Ryxn <3")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="invite", description="Add Random Picture Bot to your own server")
    async def invite(self, interaction: discord.Interaction) -> None:
        view = discord.ui.View()
        view.add_item(discord.ui.Button(label="Add to server", url=invite_url(self.bot.application_id)))
        await interaction.response.send_message(
            "Invite Random Picture Bot to your own server!", view=view
        )

    @app_commands.command(name="ping", description="Check the bot's response time")
    async def ping(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message(f"🏓 Pong! {self.bot.latency * 1000:.0f}ms")


async def setup(bot: RandomPicBot) -> None:
    await bot.add_cog(General(bot))
