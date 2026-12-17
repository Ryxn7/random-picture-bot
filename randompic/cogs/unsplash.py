from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from ..ratelimit import UserRateLimit
from ..ui import TEAL, OwnedView, error_embed, picture_embed
from ..unsplash import UNSPLASH_HOME, RateLimited, UnsplashError, UnsplashPhoto

if TYPE_CHECKING:
    from ..bot import RandomPicBot

log = logging.getLogger(__name__)


def unsplash_embed(query: str, photo: UnsplashPhoto) -> discord.Embed:
    embed = discord.Embed(
        title=query.title(),
        url=photo.page_url,
        description=photo.description,
        color=photo.color or TEAL,
    )
    photographer = discord.utils.escape_markdown(photo.photographer)
    embed.add_field(
        name="Photo by",
        value=f"[{photographer}]({photo.photographer_url}) on [Unsplash]({UNSPLASH_HOME})",
    )
    embed.set_image(url=photo.image_url)
    if photo.created:
        embed.set_footer(text=f"Taken {photo.created}")
    return embed


class AnotherOne(OwnedView):
    def __init__(self, cog: Unsplash, owner_id: int, query: str) -> None:
        super().__init__(owner_id, timeout=300)
        self.cog = cog
        self.query = query

    @discord.ui.button(label="Another one", emoji="🔁", style=discord.ButtonStyle.primary)
    async def again(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        wait = self.cog.limit.hit(interaction.user.id)
        if wait:
            await interaction.response.send_message(
                embed=error_embed(f"Slow down! Try again in {wait:.0f}s."), ephemeral=True
            )
            return
        await interaction.response.defer()
        embed, problem = await self.cog.find_picture(interaction.guild_id, self.query)
        if embed is None:
            await interaction.followup.send(embed=error_embed(problem), ephemeral=True)
            return
        await interaction.edit_original_response(embed=embed, view=self)


class Unsplash(commands.Cog):
    def __init__(self, bot: RandomPicBot) -> None:
        self.bot = bot
        # Unsplash demo apps get 50 requests/hour in total, so keep any one person from using them all.
        self.limit = UserRateLimit(rate=5, per=60)
        self._background: set[asyncio.Task] = set()

    async def find_picture(self, guild_id: int | None, query: str) -> tuple[discord.Embed | None, str]:
        """Try Unsplash first, then this server's saved pictures. Returns (embed, problem)."""
        problem = f"Couldn't find any pictures of **{discord.utils.escape_markdown(query)}**."
        if self.bot.unsplash:
            try:
                photo = await self.bot.unsplash.random_photo(query)
            except RateLimited:
                problem = "Unsplash's hourly limit has been reached. Try again later!"
                photo = None
            except UnsplashError as e:
                log.warning("Unsplash request failed: %s", e)
                problem = "Unsplash isn't responding right now. Try again in a bit."
                photo = None
            if photo:
                task = asyncio.create_task(self.bot.unsplash.track_download(photo))
                self._background.add(task)
                task.add_done_callback(self._background.discard)
                return unsplash_embed(query, photo), ""

        if guild_id is not None:
            saved = await self.bot.store.random(guild_id, query)
            if saved:
                embed = picture_embed(saved.name, saved.url, saved.added_by)
                embed.set_footer(text="From this server's saved pictures")
                return embed, ""

        if guild_id is not None:
            problem += "\nYou can save your own with `/add`."
        return None, problem

    @app_commands.command(name="randompicture", description="Get a random picture of anything")
    @app_commands.describe(query="What do you want a picture of?")
    async def randompicture(
        self, interaction: discord.Interaction, query: app_commands.Range[str, 1, 100]
    ) -> None:
        query = " ".join(query.split())
        wait = self.limit.hit(interaction.user.id)
        if wait:
            raise app_commands.CommandOnCooldown(app_commands.Cooldown(self.limit.rate, self.limit.per), wait)

        await interaction.response.defer(thinking=True)
        embed, problem = await self.find_picture(interaction.guild_id, query)
        if embed is None:
            await interaction.followup.send(embed=error_embed(problem))
            return
        view = AnotherOne(self, interaction.user.id, query)
        view.message = await interaction.followup.send(embed=embed, view=view, wait=True)


async def setup(bot: RandomPicBot) -> None:
    await bot.add_cog(Unsplash(bot))
