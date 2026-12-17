"""Start Random Picture Bot. Settings come from environment variables or a .env file."""
import logging
import sys

import discord

from randompic.bot import RandomPicBot
from randompic.config import ConfigError, load_config


def main() -> None:
    discord.utils.setup_logging(level=logging.INFO)
    try:
        config = load_config()
    except ConfigError as e:
        logging.getLogger("randompic").error("%s", e)
        sys.exit(1)

    bot = RandomPicBot(config)
    bot.run(config.discord_token, log_handler=None)


if __name__ == "__main__":
    main()
