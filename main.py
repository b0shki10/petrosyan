import os
import disnake
from disnake.ext import commands

bot = commands.Bot(command_prefix='.', intents=disnake.Intents.all())

token = "MTE0MTY5NzU0MjUzNTUxMjEyNA.G2lGsZ.ygjewJXkweNCQGhvo2IsB5zoQEQOayaZU5fEyU"

@bot.command()
async def load(ctx, extension):
    bot.load_extension(f"cogs.{extension}")

@bot.command()
async def unload(ctx, extension):
    bot.unload_extension(f"cogs.{extension}")

@bot.command()
async def reload(ctx, extension):
    bot.reload_extension(f"cogs.{extension}")

for filename in os.listdir("cogs"):
    if filename.endswith(".py"):
        if filename == "connector.py": continue
        bot.load_extension(f"cogs.{filename[:-3]}")

bot.run(token)