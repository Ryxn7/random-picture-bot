from randompic.cogs.collection import shorten, url_problem
from randompic.ratelimit import UserRateLimit


def test_url_problem():
    assert url_problem("https://i.imgur.com/a.png") is None
    assert url_problem("ftp://x/a.png") is not None
    assert url_problem("not a url") is not None
    assert "expire" in url_problem("https://cdn.discordapp.com/attachments/1/2/a.png?ex=abc&is=def")


def test_shorten():
    assert shorten("abc") == "abc"
    long = "https://example.com/" + "x" * 300
    out = shorten(long)
    assert len(out) == 100 and "…" in out and out.startswith("https://") and out.endswith("x")


def test_rate_limit():
    now = [0.0]
    limit = UserRateLimit(rate=2, per=10, clock=lambda: now[0])
    assert limit.hit(1) == 0 and limit.hit(1) == 0
    assert limit.hit(1) == 10          # third within window is blocked
    assert limit.hit(2) == 0           # other users unaffected
    now[0] = 10.5
    assert limit.hit(1) == 0           # window has slid
