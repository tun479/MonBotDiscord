import discord
from discord.ext import commands
import asyncio
import time
import os

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

cycles = {}

@bot.event
async def on_ready():
    print(f"{bot.user} est connecté !")

@bot.command()
async def planter(ctx):
    if ctx.channel.id in cycles:
        await ctx.send("⚠ Un cycle est déjà en cours dans ce salon.")
        return

    await ctx.send("🌱 Graine plantée ! Je te rappellerai d’arroser dans 25 minutes.")
    start_time = time.time()
    task = asyncio.create_task(timer_arrosage(ctx, start_time))
    cycles[ctx.channel.id] = {
        "task": task,
        "arroser": False,
        "start": start_time,
        "phase": "arrosage"
    }

async def timer_arrosage(ctx, start_time):
    await asyncio.sleep(25 * 60)
    if ctx.channel.id in cycles and cycles[ctx.channel.id]["phase"] == "arrosage":
        await ctx.send("💧 Il est temps d’arroser ta plante ! Tape !arroser quand c'est fait.")

@bot.command()
async def arroser(ctx):
    if ctx.channel.id not in cycles:
        await ctx.send("⚠ Aucun cycle en cours dans ce salon.")
        return

    if cycles[ctx.channel.id]["arroser"]:
        await ctx.send("⚠ Tu as déjà arrosé.")
        return

    cycles[ctx.channel.id]["arroser"] = True
    cycles[ctx.channel.id]["phase"] = "recolte"
    cycles[ctx.channel.id]["start"] = time.time()
    await ctx.send("✅ Arrosage confirmé ! Je te rappellerai de récolter dans 1h30.")
    asyncio.create_task(timer_recolte(ctx))

async def timer_recolte(ctx):
    await asyncio.sleep(90 * 60)
    if ctx.channel.id in cycles and cycles[ctx.channel.id]["phase"] == "recolte":
        await ctx.send("🌾 Ta plante est prête ! Va la récolter.")
        del cycles[ctx.channel.id]

@bot.command()
async def status(ctx):
    if ctx.channel.id not in cycles:
        await ctx.send("⚠ Aucun cycle en cours dans ce salon.")
        return

    cycle = cycles[ctx.channel.id]
    now = time.time()

    if cycle["phase"] == "arrosage":
        total = 25 * 60
        elapsed = now - cycle["start"]
        remaining = max(0, int(total - elapsed))
        minutes, seconds = divmod(remaining, 60)
        await ctx.send(f"⏳ Phase Arrosage : {minutes} min {seconds} s restantes.")
    elif cycle["phase"] == "recolte":
        total = 90 * 60
        elapsed = now - cycle["start"]
        remaining = max(0, int(total - elapsed))
        minutes, seconds = divmod(remaining, 60)
        await ctx.send(f"⏳ Phase Cueillette : {minutes} min {seconds} s restantes.")

@bot.command()
async def stop(ctx):
    if ctx.channel.id in cycles:
        cycles[ctx.channel.id]["task"].cancel()
        del cycles[ctx.channel.id]
        await ctx.send("⛔ Cycle annulé.")
    else:
        await ctx.send("⚠ Aucun cycle en cours à annuler.")

bot.run(TOKEN)
