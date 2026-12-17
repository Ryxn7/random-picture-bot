"""Shared embed colours, helpers and interactive views."""
from __future__ import annotations

import discord

TEAL = 0x4ADEDE
PURPLE = 0x5E59EB
RED = 0xE74C3C


def error_embed(message: str) -> discord.Embed:
    return discord.Embed(description=f"⚠️ {message}", color=RED)


async def send(interaction: discord.Interaction, **kwargs) -> None:
    """Respond to an interaction whether or not it has already been responded to/deferred."""
    if interaction.response.is_done():
        await interaction.followup.send(**kwargs)
    else:
        await interaction.response.send_message(**kwargs)


class OwnedView(discord.ui.View):
    """A view whose buttons only the person who ran the command can press."""

    message: discord.Message | None = None

    def __init__(self, owner_id: int, *, timeout: float = 180) -> None:
        super().__init__(timeout=timeout)
        self.owner_id = owner_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                embed=error_embed("These buttons belong to whoever ran the command. Run it yourself!"),
                ephemeral=True,
            )
            return False
        return True

    async def on_timeout(self) -> None:
        if self.message is None:
            return
        for item in self.children:
            if isinstance(item, (discord.ui.Button, discord.ui.Select)):
                item.disabled = True
        try:
            await self.message.edit(view=self)
        except discord.HTTPException:
            pass


class Paginator(OwnedView):
    """Flip through a list of embeds with ◀ / ▶ buttons."""

    def __init__(self, owner_id: int, pages: list[discord.Embed]) -> None:
        super().__init__(owner_id)
        self.pages = pages
        self.index = 0
        self._refresh()

    def _refresh(self) -> None:
        self.previous.disabled = self.index == 0
        self.next.disabled = self.index >= len(self.pages) - 1
        self.counter.label = f"{self.index + 1} / {len(self.pages)}"

    @discord.ui.button(emoji="◀️", style=discord.ButtonStyle.secondary)
    async def previous(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        self.index -= 1
        self._refresh()
        await interaction.response.edit_message(embed=self.pages[self.index], view=self)

    @discord.ui.button(label="1 / 1", style=discord.ButtonStyle.secondary, disabled=True)
    async def counter(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        pass

    @discord.ui.button(emoji="▶️", style=discord.ButtonStyle.secondary)
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        self.index += 1
        self._refresh()
        await interaction.response.edit_message(embed=self.pages[self.index], view=self)


def picture_embed(name: str, url: str, added_by: int | None = None) -> discord.Embed:
    """Embed for a picture from a server's saved collection."""
    description = f"[Open image]({url})"
    if added_by:
        description += f" · added by <@{added_by}>"
    embed = discord.Embed(title=name.title(), description=description, color=PURPLE)
    embed.set_image(url=url)
    return embed
