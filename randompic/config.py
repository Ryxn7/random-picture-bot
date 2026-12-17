from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


class ConfigError(RuntimeError):
    """Raised when required settings are missing or malformed."""


@dataclass(frozen=True)
class Config:
    discord_token: str
    unsplash_access_key: str | None
    database_path: Path
    dev_guild_id: int | None
    sync_commands: bool


def _optional_int(name: str) -> int | None:
    value = os.getenv(name, "").strip()
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        raise ConfigError(f"{name} must be a number, got {value!r}") from None


def _bool(name: str, default: bool) -> bool:
    value = os.getenv(name, "").strip().lower()
    if not value:
        return default
    return value in {"1", "true", "yes", "on"}


def load_config() -> Config:
    """Read settings from the environment (and a local .env file, if present)."""
    load_dotenv()

    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token:
        raise ConfigError(
            "DISCORD_TOKEN is not set. Copy .env.example to .env and fill it in."
        )

    return Config(
        discord_token=token,
        unsplash_access_key=os.getenv("UNSPLASH_ACCESS_KEY", "").strip() or None,
        database_path=Path(os.getenv("DATABASE_PATH", "data/pictures.db")),
        dev_guild_id=_optional_int("DEV_GUILD_ID"),
        sync_commands=_bool("SYNC_COMMANDS", True),
    )
