import pytest

from randompic.storage import PictureStore, normalize_name

GUILD = 111


@pytest.fixture
async def store(tmp_path):
    s = PictureStore(tmp_path / "test.db")
    assert await s.open() is True
    yield s
    await s.close()


def test_normalize_name():
    assert normalize_name("  Big   DOG ") == "big dog"


async def test_reopen_reports_existing(tmp_path):
    s = PictureStore(tmp_path / "x.db")
    assert await s.open() is True
    await s.close()
    assert await s.open() is False
    await s.close()


async def test_add_find_and_duplicates(store):
    assert await store.add(GUILD, "Akali", "https://x/a.png", 42) is True
    assert await store.add(GUILD, "akali ", "https://x/a.png", 43) is False
    pic = await store.find(GUILD, "AKALI", "https://x/a.png")
    assert pic is not None and pic.added_by == 42 and pic.name == "akali"


async def test_collections_are_per_server(store):
    await store.add(GUILD, "cat", "https://x/c.png", 1)
    assert await store.random(222, "cat") is None
    assert (await store.random(GUILD, "cat")).url == "https://x/c.png"


async def test_topics_and_delete(store):
    await store.add(GUILD, "cat", "https://x/1.png", 1)
    await store.add(GUILD, "cat", "https://x/2.png", 1)
    await store.add(GUILD, "dog", "https://x/3.png", 1)
    assert await store.topics(GUILD) == [("cat", 2), ("dog", 1)]

    pics = await store.pictures(GUILD, "cat")
    assert await store.delete(GUILD, pics[0].id) is True
    assert await store.delete(222, pics[1].id) is False  # other server can't delete it
    assert await store.topics(GUILD) == [("cat", 1), ("dog", 1)]


async def test_search_topics_prefix_first_and_escapes(store):
    for name in ["hotdog", "dog", "doge", "100%_real"]:
        await store.add(GUILD, name, f"https://x/{name}.png", 1)
    assert await store.search_topics(GUILD, "dog") == ["dog", "doge", "hotdog"]
    assert await store.search_topics(GUILD, "%") == ["100%_real"]
    assert await store.search_topics(GUILD, "") == ["100%_real", "dog", "doge", "hotdog"]
