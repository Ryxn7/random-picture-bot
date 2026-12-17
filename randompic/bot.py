from __future__ import annotations

import logging
import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

from . import __version__
from .config import Config
from .storage import PictureStore
from .ui import error_embed, send
from .unsplash import UnsplashClient

log = logging.getLogger("randompic")

EXTENSIONS = (
    "randompic.cogs.general",
    "randompic.cogs.unsplash",
    "randompic.cogs.collection",
)


class RandomPicBot(commands.Bot):
    http_session: aiohttp.ClientSession
    unsplash: UnsplashClient | None

    def __init__(self, config: Config) -> None:
        # Slash commands need no privileged intents (no message content, no member list).
        intents = discord.Intents.none()
        intents.guilds = True
        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=intents,
            help_command=None,
            activity=discord.Game(name="/help"),
        )
        self.config = config
        self.store = PictureStore(config.database_path)
        self.unsplash = None
        self.tree.on_error = self.on_app_command_error

    async def setup_hook(self) -> None:
        self.http_session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=15),
            headers={"User-Agent": f"RandomPicBot/{__version__}"},
        )
        if self.config.unsplash_access_key:
            self.unsplash = UnsplashClient(self.http_session, self.config.unsplash_access_key)
        else:
            log.warning("UNSPLASH_ACCESS_KEY is not set; /randompicture will only use saved pictures.")

        await self.store.open()

        for extension in EXTENSIONS:
            await self.load_extension(extension)

        if self.config.sync_commands:
            await self.sync_commands()

    async def sync_commands(self) -> None:
        """Register slash commands with Discord.

        With DEV_GUILD_ID set they are registered to that one server, where updates show up
        instantly. Without it they are registered globally (all servers).
        """
        if self.config.dev_guild_id:
            guild = discord.Object(id=self.config.dev_guild_id)
            self.tree.copy_global_to(guild=guild)
            synced = await self.tree.sync(guild=guild)
            log.info("Synced %d command(s) to dev server %s", len(synced), guild.id)
        else:
            synced = await self.tree.sync()
            log.info("Synced %d global command(s)", len(synced))

    async def on_ready(self) -> None:
        assert self.user is not None
        log.info("Logged in as %s (id %s) in %d server(s)", self.user, self.user.id, len(self.guilds))

    async def close(self) -> None:
        await super().close()
        await self.store.close()
        if hasattr(self, "http_session"):
            await self.http_session.close()

    async def on_app_command_error(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ) -> None:
        if isinstance(error, app_commands.CommandOnCooldown):
            message = f"Slow down! Try again in {error.retry_after:.0f}s."
        elif isinstance(error, app_commands.NoPrivateMessage):
            message = "That command only works inside a server."
        elif isinstance(error, app_commands.CheckFailure):
            message = "You can't use that command here."
        else:
            command = interaction.command.qualified_name if interaction.command else "?"
            log.error("Error in /%s", command, exc_info=error)
            message = "Something went wrong running that command. Please try again."
        try:
            await send(interaction, embed=error_embed(message), ephemeral=True)
        except discord.HTTPException:
            pass
