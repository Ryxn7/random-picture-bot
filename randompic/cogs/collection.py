"""Each server's own saved picture collection: /add, /remove, /list, /picture."""
from __future__ import annotations

import asyncio
import difflib
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

from ..storage import normalize_name
from ..ui import PURPLE, Paginator, error_embed, picture_embed

if TYPE_CHECKING:
    from ..bot import RandomPicBot
    from ..storage import PictureStore

TOPICS_PER_PAGE = 20
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".avif")
DISCORD_CDN_HOSTS = {"cdn.discordapp.com", "media.discordapp.net"}


def url_problem(url: str) -> str | None:
    """Why `url` can't be saved, or None if it's fine."""
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return "That isn't a valid link. It should start with `https://`."
    if parts.hostname in DISCORD_CDN_HOSTS and "ex=" in parts.query:
        return (
            "Discord attachment links expire after about a day, so the picture would stop working. "
            "Upload it to an image host (like Imgur) and use that link instead."
        )
    return None


async def looks_like_image(session: aiohttp.ClientSession, url: str) -> bool | None:
    """True/False if we could tell whether `url` is an image, None if we couldn't check."""
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=6)) as resp:
            if resp.status in (404, 410):
                return False
            if resp.status >= 400:
                return None  # Some hosts block bots; don't reject over that.
            content_type = resp.headers.get("Content-Type", "").lower()
            if content_type.startswith("image/"):
                return True
            if urlsplit(str(resp.url)).path.lower().endswith(IMAGE_EXTENSIONS):
                return None
            return False
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
        return None


def shorten(text: str, limit: int = 100) -> str:
    if len(text) <= limit:
        return text
    half = (limit - 1) // 2
    return f"{text[:half]}…{text[-(limit - 1 - half):]}"


class Collection(commands.Cog):
    def __init__(self, bot: RandomPicBot) -> None:
        self.bot = bot

    @property
    def store(self) -> PictureStore:
        return self.bot.store

    # ---- autocomplete -------------------------------------------------

    async def topic_autocomplete(
        self, interaction: discord.Interaction, current: str
    ) -> list[app_commands.Choice[str]]:
        if interaction.guild_id is None:
            return []
        names = await self.store.search_topics(interaction.guild_id, current)
        return [app_commands.Choice(name=n, value=n) for n in names]

    async def picture_autocomplete(
        self, interaction: discord.Interaction, current: str
    ) -> list[app_commands.Choice[str]]:
        name = getattr(interaction.namespace, "name", None)
        if interaction.guild_id is None or not name:
            return []
        needle = current.strip().lower()
        choices = []
        for pic in await self.store.pictures(interaction.guild_id, name):
            if needle and needle not in pic.url.lower():
                continue
            choices.append(app_commands.Choice(name=shorten(pic.url), value=str(pic.id)))
        return choices[:25]

    # ---- commands -----------------------------------------------------

    @app_commands.command(name="add", description="Save a picture link to this server's collection")
    @app_commands.describe(
        name="What it's a picture of, e.g. akali",
        url="A direct link to the image (right-click an image → Copy image address)",
    )
    @app_commands.guild_only()
    @app_commands.autocomplete(name=topic_autocomplete)
    async def add(
        self,
        interaction: discord.Interaction,
        name: app_commands.Range[str, 1, 100],
        url: app_commands.Range[str, 1, 1000],
    ) -> None:
        assert interaction.guild_id is not None
        topic, url = normalize_name(name), url.strip()
        if not topic:
            await interaction.response.send_message(embed=error_embed("Give the picture a name."), ephemeral=True)
            return
        if problem := url_problem(url):
            await interaction.response.send_message(embed=error_embed(problem), ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        if await looks_like_image(self.bot.http_session, url) is False:
            await interaction.followup.send(
                embed=error_embed(
                    "That link doesn't point to an image (it may be a web page). "
                    "Right-click the image itself and choose **Copy image address**."
                )
            )
            return

        if not await self.store.add(interaction.guild_id, topic, url, interaction.user.id):
            await interaction.followup.send(embed=error_embed(f"That picture is already saved under **{topic}**."))
            return

        embed = picture_embed(topic, url)
        embed.title = f"Saved to {topic.title()}"
        embed.set_footer(text=f"Get it with /picture {topic}")
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="remove", description="Remove a saved picture from this server's collection")
    @app_commands.describe(name="Which topic it's saved under", picture="Which picture to remove")
    @app_commands.guild_only()
    @app_commands.autocomplete(name=topic_autocomplete, picture=picture_autocomplete)
    async def remove(self, interaction: discord.Interaction, name: str, picture: str) -> None:
        assert interaction.guild_id is not None
        topic = normalize_name(name)
        if picture.isdigit():
            pic = await self.store.get(interaction.guild_id, int(picture))
            if pic and pic.name != topic:
                pic = None
        else:
            pic = await self.store.find(interaction.guild_id, topic, picture.strip())

        if pic is None:
            await interaction.response.send_message(
                embed=error_embed(f"Couldn't find that picture under **{topic}**. Pick one from the list as you type."),
                ephemeral=True,
            )
            return

        perms = interaction.permissions
        if pic.added_by != interaction.user.id and not perms.manage_guild:
            await interaction.response.send_message(
                embed=error_embed("You can only remove pictures you added (or any, with **Manage Server**)."),
                ephemeral=True,
            )
            return

        await self.store.delete(interaction.guild_id, pic.id)
        await interaction.response.send_message(f"🗑️ Removed `{shorten(pic.url, 200)}` from **{topic}**.", ephemeral=True)

    @app_commands.command(name="list", description="Every topic in this server's saved collection")
    @app_commands.guild_only()
    async def list_topics(self, interaction: discord.Interaction) -> None:
        assert interaction.guild_id is not None
        topics = await self.store.topics(interaction.guild_id)
        if not topics:
            await interaction.response.send_message(
                "This server hasn't saved any pictures yet. Add one with `/add`!", ephemeral=True
            )
            return

        total = sum(n for _, n in topics)
        pages = []
        for start in range(0, len(topics), TOPICS_PER_PAGE):
            chunk = topics[start : start + TOPICS_PER_PAGE]
            lines = [
                f"**{discord.utils.escape_markdown(name)}** · {n} picture{'s' if n != 1 else ''}"
                for name, n in chunk
            ]
            embed = discord.Embed(title="Saved pictures", description="\n".join(lines), color=PURPLE)
            embed.set_footer(text=f"{len(topics)} topics · {total} pictures · use /picture to view")
            pages.append(embed)

        if len(pages) == 1:
            await interaction.response.send_message(embed=pages[0])
            return
        view = Paginator(interaction.user.id, pages)
        await interaction.response.send_message(embed=pages[0], view=view)
        view.message = await interaction.original_response()

    @app_commands.command(name="picture", description="A random picture from this server's saved collection")
    @app_commands.describe(name="Which topic")
    @app_commands.guild_only()
    @app_commands.autocomplete(name=topic_autocomplete)
    async def picture(self, interaction: discord.Interaction, name: str) -> None:
        assert interaction.guild_id is not None
        pic = await self.store.random(interaction.guild_id, name)
        if pic:
            await interaction.response.send_message(embed=picture_embed(pic.name, pic.url, pic.added_by))
            return

        topic = normalize_name(name)
        names = [n for n, _ in await self.store.topics(interaction.guild_id)]
        message = f"Nothing is saved under **{discord.utils.escape_markdown(topic)}**."
        if close := difflib.get_close_matches(topic, names, n=3):
            message += " Did you mean " + ", ".join(f"**{c}**" for c in close) + "?"
        message += "\nSee everything with `/list`, or save one with `/add`."
        await interaction.response.send_message(embed=error_embed(message), ephemeral=True)


async def setup(bot: RandomPicBot) -> None:
    await bot.add_cog(Collection(bot))
