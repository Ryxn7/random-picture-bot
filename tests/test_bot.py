"""Build the real bot (without connecting to Discord) and check every command registers cleanly."""
import discord

from randompic.bot import RandomPicBot
from randompic.config import Config


async def test_bot_loads_all_commands(tmp_path):
    config = Config(
        discord_token="x",
        unsplash_access_key="k",
        database_path=tmp_path / "bot.db",
        dev_guild_id=None,
        sync_commands=False,
    )
    bot = RandomPicBot(config)
    await bot._async_setup_hook()  # loop-bound internals, normally done by login()
    await bot.setup_hook()
    try:
        names = sorted(c.name for c in bot.tree.get_commands())
        assert names == ["add", "help", "invite", "list", "picture", "ping", "randompicture", "remove"]

        # Serialising to Discord's JSON format validates names, descriptions, option limits, etc.
        for command in bot.tree.get_commands():
            payload = command.to_dict(bot.tree)
            assert payload["description"]
            assert len(payload["description"]) <= 100

        guild_only = {c.name for c in bot.tree.get_commands() if c.guild_only}
        assert guild_only == {"add", "remove", "list", "picture"}
        assert bot.intents.message_content is False and bot.intents.members is False
    finally:
        await bot.close()
