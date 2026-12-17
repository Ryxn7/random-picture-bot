import pytest
from aiohttp import web

from randompic.unsplash import RateLimited, UnsplashClient, UnsplashError, parse_photo, with_utm
import randompic.unsplash as unsplash_module

SAMPLE = {
    "created_at": "2021-05-04T10:00:00Z",
    "color": "#0c2626",
    "description": None,
    "alt_description": "brown dog on grass",
    "urls": {"regular": "https://images.unsplash.com/photo-1?w=1080"},
    "links": {
        "html": "https://unsplash.com/photos/abc",
        "download_location": "https://api.unsplash.com/photos/abc/download",
    },
    "user": {"name": "Jane Doe", "links": {"html": "https://unsplash.com/@jane"}},
}


def test_with_utm_keeps_existing_query():
    url = with_utm("https://unsplash.com/photos/abc?x=1")
    assert "x=1" in url and "utm_source=random_pic_bot" in url and "utm_medium=referral" in url


def test_parse_photo():
    p = parse_photo(SAMPLE)
    assert p.image_url == SAMPLE["urls"]["regular"]
    assert p.description == "Brown dog on grass"
    assert p.photographer == "Jane Doe"
    assert "utm_source" in p.photographer_url and "utm_source" in p.page_url
    assert p.created == "2021-05-04"
    assert p.color == 0x0C2626


@pytest.fixture
async def fake_unsplash():
    """Run a tiny local server that behaves like the Unsplash API."""
    state = {"status": 200, "seen": []}

    async def random_photo(request):
        state["seen"].append(dict(request.query) | {"auth": request.headers.get("Authorization")})
        if state["status"] != 200:
            return web.Response(status=state["status"], text="nope")
        return web.json_response(SAMPLE)

    app = web.Application()
    app.router.add_get("/photos/random", random_photo)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = site._server.sockets[0].getsockname()[1]
    yield f"http://127.0.0.1:{port}", state
    await runner.cleanup()


@pytest.fixture
async def client(fake_unsplash, monkeypatch):
    import aiohttp

    root, state = fake_unsplash
    monkeypatch.setattr(unsplash_module, "API_ROOT", root)
    async with aiohttp.ClientSession() as session:
        yield UnsplashClient(session, "KEY"), state


async def test_random_photo_ok(client):
    c, state = client
    photo = await c.random_photo("dog")
    assert photo.photographer == "Jane Doe"
    assert state["seen"][0] == {"query": "dog", "content_filter": "high", "auth": "Client-ID KEY"}


@pytest.mark.parametrize(
    "status, expected",
    [(404, None), (403, RateLimited), (401, UnsplashError), (500, UnsplashError)],
)
async def test_random_photo_errors(client, status, expected):
    c, state = client
    state["status"] = status
    if expected is None:
        assert await c.random_photo("zzzz") is None
    else:
        with pytest.raises(expected):
            await c.random_photo("dog")
