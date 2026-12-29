import os
import asyncio

import discord
from discord.ext import commands

# ---------- CONFIG (tutto da Render Environment, mai nel codice) ----------
TOKEN = os.environ["MTU4NzUxMjQ0ODE5MjM0ODIwMg.GpmItT.Y88LP8mlbQgb0lFSALLPoDX3FBH0QZamzIXwXo"]
GUILD_ID = int(os.environ["1587468931457622184"])

# ---------- BOT ----------
bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
    print(f"✅ Bot online come {bot.user} (GUILD_ID={GUILD_ID}) — pronto su Discord")

# ---------- REACTION ROOLS (come su Retail.go / Insiderz) ----------
ROLE_MAP = [
    ("🇮🇹", "IT"),
    ("🇬🇧", "EN"),
    ("⚡", "VIP"),
    ("🔔", "Reminder"),
]

# Il self-assign non è un messaggio: è una reaction su un messaggio del bot.
@bot.event
async def on_raw_reaction_add(payload):
    channel_id = payload.channel_id

    # Solo nel server giusto e solo nei canali chiamati "roles".
    if payload.guild_id != GUILD_ID:
        return
    channel = bot.get_channel(channel_id)
    if not channel or channel.name != "roles":
        return

    emoji = str(payload.emoji)
    role_name = next((rn for e, rn in ROLE_MAP if e == emoji), None)
    if not role_name:
        return

    # Assegna il ruolo a chi ha reagito al messaggio di self-assign del bot.
    guild = bot.get_guild(payload.guild_id)
    member = guild.get_member(payload.user_id) if guild else None
    if member and not member.bot:
        try:
            role = discord.utils.get(guild.roles, name=role_name)
            if role and role not in member.roles:
                await member.add_roles(role)
                print(f"✅ {member} ha ottenuto il ruolo {role_name}")
        except Exception as e:
            print(f"❌ Errore su {member}: {e}")


# ---------- COMANDO TEST (dopo il deploy, prova: !ping) ----------
@bot.command(name="ping")
async def ping(ctx):
    await ctx.reply(f"Pong! 🎟️ Latenza: {round(bot.latency * 1000)}ms")


if __name__ == "__main__":
    asyncio.run(bot.start(TOKEN))
