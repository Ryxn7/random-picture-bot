"""SQLite storage for each server's saved picture collection."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS pictures (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id  INTEGER NOT NULL,
    name      TEXT    NOT NULL,
    url       TEXT    NOT NULL,
    added_by  INTEGER,
    added_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (guild_id, name, url)
);
CREATE INDEX IF NOT EXISTS idx_pictures_guild_name ON pictures (guild_id, name);
"""


def normalize_name(name: str) -> str:
    """Topic names are case-insensitive and ignore extra whitespace."""
    return " ".join(name.split()).lower()


@dataclass(frozen=True)
class Picture:
    id: int
    guild_id: int
    name: str
    url: str
    added_by: int | None
    added_at: str


class PictureStore:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self._db: aiosqlite.Connection | None = None

    async def open(self) -> bool:
        """Open (creating if needed) the database. Returns True if it was newly created."""
        created = not self.path.exists()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._db = await aiosqlite.connect(self.path)
        self._db.row_factory = aiosqlite.Row
        await self._db.executescript(SCHEMA)
        await self._db.commit()
        return created

    async def close(self) -> None:
        if self._db is not None:
            await self._db.close()
            self._db = None

    @property
    def db(self) -> aiosqlite.Connection:
        if self._db is None:
            raise RuntimeError("PictureStore.open() has not been called")
        return self._db

    async def add(self, guild_id: int, name: str, url: str, added_by: int | None) -> bool:
        """Save a picture. Returns False if that exact picture is already saved under that name."""
        cursor = await self.db.execute(
            "INSERT OR IGNORE INTO pictures (guild_id, name, url, added_by) VALUES (?, ?, ?, ?)",
            (guild_id, normalize_name(name), url, added_by),
        )
        await self.db.commit()
        return cursor.rowcount == 1

    async def get(self, guild_id: int, picture_id: int) -> Picture | None:
        async with self.db.execute(
            "SELECT * FROM pictures WHERE guild_id = ? AND id = ?", (guild_id, picture_id)
        ) as cursor:
            row = await cursor.fetchone()
        return Picture(**dict(row)) if row else None

    async def find(self, guild_id: int, name: str, url: str) -> Picture | None:
        async with self.db.execute(
            "SELECT * FROM pictures WHERE guild_id = ? AND name = ? AND url = ?",
            (guild_id, normalize_name(name), url),
        ) as cursor:
            row = await cursor.fetchone()
        return Picture(**dict(row)) if row else None

    async def delete(self, guild_id: int, picture_id: int) -> bool:
        cursor = await self.db.execute(
            "DELETE FROM pictures WHERE guild_id = ? AND id = ?", (guild_id, picture_id)
        )
        await self.db.commit()
        return cursor.rowcount == 1

    async def random(self, guild_id: int, name: str) -> Picture | None:
        async with self.db.execute(
            "SELECT * FROM pictures WHERE guild_id = ? AND name = ? ORDER BY RANDOM() LIMIT 1",
            (guild_id, normalize_name(name)),
        ) as cursor:
            row = await cursor.fetchone()
        return Picture(**dict(row)) if row else None

    async def pictures(self, guild_id: int, name: str) -> list[Picture]:
        async with self.db.execute(
            "SELECT * FROM pictures WHERE guild_id = ? AND name = ? ORDER BY id",
            (guild_id, normalize_name(name)),
        ) as cursor:
            rows = await cursor.fetchall()
        return [Picture(**dict(r)) for r in rows]

    async def topics(self, guild_id: int) -> list[tuple[str, int]]:
        """All topic names in a server, with how many pictures each has."""
        async with self.db.execute(
            "SELECT name, COUNT(*) AS n FROM pictures WHERE guild_id = ? GROUP BY name ORDER BY name",
            (guild_id,),
        ) as cursor:
            rows = await cursor.fetchall()
        return [(r["name"], r["n"]) for r in rows]

    async def search_topics(self, guild_id: int, text: str, limit: int = 25) -> list[str]:
        """Topic names containing `text`, prefix matches first. Used for autocomplete."""
        needle = normalize_name(text)
        escaped = needle.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        async with self.db.execute(
            """
            SELECT DISTINCT name FROM pictures
            WHERE guild_id = ? AND name LIKE ? ESCAPE '\\'
            ORDER BY (name NOT LIKE ? ESCAPE '\\'), name
            LIMIT ?
            """,
            (guild_id, f"%{escaped}%", f"{escaped}%", limit),
        ) as cursor:
            rows = await cursor.fetchall()
        return [r["name"] for r in rows]
