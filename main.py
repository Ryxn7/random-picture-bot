import os
from discord.ext import commands
import json

with open("data/database.json", "r") as f:
    data = json.load(f)

token = data["token"]
client = commands.Bot(command_prefix='b.', case_insensitive=True)
client.remove_command('help')


def loadCogs():
   for file in os.listdir("cogs"):
       if file.endswith(".py"):
           name = file[:-3]
           client.load_extension(f"cogs.{name}")
           print(f"Loaded cogs.{name}")

loadCogs()
client.run(token)