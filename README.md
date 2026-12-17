# Random Picture Bot

A Discord bot that sends a random picture of anything you ask for, using Unsplash. Each server can also build its own saved collection of pictures.

**[Add Random Picture Bot to your server](https://discord.com/oauth2/authorize?client_id=929541715453431899&scope=bot+applications.commands&permissions=18432)**

## Commands

| Command | What it does |
| --- | --- |
| `/randompicture query` | A random Unsplash photo of anything, with an **Another one** button. Falls back to the server's saved pictures. |
| `/picture name` | A random picture from this server's saved collection (with autocomplete). |
| `/add name url` | Save an image link to this server's collection. |
| `/remove name picture` | Remove a saved picture. Anyone can remove their own; Manage Server can remove any. |
| `/list` | Every topic in this server's collection. |
| `/help`, `/invite`, `/ping` | The usual. |

## Running it

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then fill in DISCORD_TOKEN and UNSPLASH_ACCESS_KEY
python main.py
```

Slash commands register when the bot starts. Global registration can take a few minutes to show up in Discord. To see changes instantly while testing, set `DEV_GUILD_ID` in `.env` to your test server's ID.

### Discord Developer Portal settings

- **Bot → Privileged Gateway Intents:** none are needed. You can turn off Message Content and Server Members.
- **Invite link:** use `/invite`, or OAuth2 → URL Generator with the `bot` and `applications.commands` scopes and the *Send Messages* and *Embed Links* permissions.

## Data

Saved pictures are kept in a SQLite file (`data/pictures.db` by default; change it with `DATABASE_PATH`).

If you host somewhere with a temporary filesystem, point `DATABASE_PATH` at a persistent volume. Otherwise the saved pictures are lost each time the bot restarts.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Changelog

### v2.0 (2026-12-17)

- Rebuilt on discord.py 2.x.
- `/randompicture` now credits the photographer, uses safe search and has an **Another one** button.
- Saved pictures are stored in SQLite instead of being pushed to GitHub.
- Added autocomplete for `/picture` and `/remove`, and paging for `/list`.
- The invite link now asks only for the permissions the bot needs.

### v1.9 (2022-11-21)

- Moved all commands to slash commands.
- Minor bug fixes.

### v1.8 (2022-09-06)

- `b.add` now accepts any picture, not just preset ones.
- Minor bug fixes.

### v1.7 (2022-09-05)

- Saved pictures are now kept separately for each server.

### v1.6 (2022-08-19)

- Saved data is now backed up to GitHub automatically.
- Added `b.gitpush` (admin only).

### v1.5 (2022-08-12)

- Added `b.remove` (alias `b.r`).

### v1.4 (2022-08-11)

- Added `b.add`, `b.picture` and `b.list`.
- Minor bug fixes.

### v1.3 (2022-08-10)

- Added a command list, `b.commands` (alias `b.c`).

### v1.2 (2022-08-09)

- Added `b.invite` (alias `b.i`).

### v1.1 (2022-08-04)

- Added `b.help` (alias `b.h`).
- Renamed `r.(image)` to `b.randompic (image)` (alias `b.rp`).

### v1.0 (2022-07-31)

- Initial release.

## License

[MIT](LICENSE)
