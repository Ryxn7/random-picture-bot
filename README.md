# Random Picture Bot

A Discord bot that sends a random picture of anything you ask for, using Unsplash. Each server can also build its own saved collection of pictures.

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

## License

[MIT](LICENSE)
