"""Minimal async client for the Unsplash API (https://unsplash.com/documentation)."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from urllib.parse import urlencode, urlsplit, urlunsplit, parse_qsl

import aiohttp

log = logging.getLogger(__name__)

API_ROOT = "https://api.unsplash.com"
APP_NAME = "random_pic_bot"
UNSPLASH_HOME = f"https://unsplash.com/?utm_source={APP_NAME}&utm_medium=referral"


class UnsplashError(Exception):
    """Unsplash could not be reached or rejected the request."""


class RateLimited(UnsplashError):
    """The hourly Unsplash request limit has been used up."""


@dataclass(frozen=True)
class UnsplashPhoto:
    image_url: str
    page_url: str
    description: str | None
    photographer: str
    photographer_url: str
    created: str | None
    color: int | None
    download_location: str | None


def with_utm(url: str) -> str:
    """Unsplash requires UTM parameters on links back to their site."""
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query))
    query.update(utm_source=APP_NAME, utm_medium="referral")
    return urlunsplit(parts._replace(query=urlencode(query)))


def parse_photo(data: dict) -> UnsplashPhoto:
    user = data.get("user") or {}
    color = data.get("color")
    try:
        color_int = int(color.lstrip("#"), 16) if color else None
    except ValueError:
        color_int = None
    description = data.get("description") or data.get("alt_description")
    return UnsplashPhoto(
        image_url=data["urls"]["regular"],
        page_url=with_utm(data["links"]["html"]),
        description=description.strip().capitalize() if description else None,
        photographer=user.get("name") or user.get("username") or "Unknown",
        photographer_url=with_utm(user.get("links", {}).get("html", "https://unsplash.com")),
        created=(data.get("created_at") or "")[:10] or None,
        color=color_int,
        download_location=data.get("links", {}).get("download_location"),
    )


class UnsplashClient:
    def __init__(self, session: aiohttp.ClientSession, access_key: str) -> None:
        self.session = session
        self.headers = {"Authorization": f"Client-ID {access_key}", "Accept-Version": "v1"}

    async def random_photo(self, query: str) -> UnsplashPhoto | None:
        """A random photo matching `query`, or None if Unsplash has nothing for it."""
        params = {"query": query, "content_filter": "high"}
        try:
            async with self.session.get(
                f"{API_ROOT}/photos/random", params=params, headers=self.headers
            ) as resp:
                if resp.status == 404:
                    return None
                if resp.status in (403, 429):
                    raise RateLimited("Unsplash rate limit reached")
                if resp.status == 401:
                    raise UnsplashError("Unsplash rejected the access key (401)")
                if resp.status != 200:
                    body = await resp.text()
                    raise UnsplashError(f"Unsplash returned {resp.status}: {body[:200]}")
                data = await resp.json()
        except aiohttp.ClientError as e:
            raise UnsplashError(f"Could not reach Unsplash: {e}") from e
        return parse_photo(data)

    async def track_download(self, photo: UnsplashPhoto) -> None:
        """Unsplash's API guidelines ask apps to ping this when a photo is used."""
        if not photo.download_location:
            return
        try:
            async with self.session.get(photo.download_location, headers=self.headers):
                pass
        except aiohttp.ClientError as e:
            log.debug("Download tracking failed: %s", e)
