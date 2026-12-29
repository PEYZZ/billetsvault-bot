import os
import discord
from discord.ext import commands

# ---------- BOT ----------
bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
    print(f"✅ Bot online come {bot.user} (GUILD_ID={GUILD_ID}) — pronto su Discord")

# ---------- REACTION ROOLS (come su Retail.go / Insiderz) ----------
@bot.event
async def on_message(message):
    # Ignora i messaggi del bot stesso per evitare loop
    if message.author.bot:
        return
    # Reazione automatica al messaggio di self-assign nel canale #roles
    if message.channel.name == "roles":
        for reaction, role_name in [
            ("🇮🇹", "IT"),
            ("🇬🇧", "EN"),
            ("⚡", "VIP"),
            ("🔔", "Reminder"),
        ]:
            for r, u in message.reactions:
                if r.emoji == reaction and not message.author.bot:
                    role = discord.utils.get(message.guild.roles, name=role_name)
                    if role:
                        await u.add_role(role)

# ---------- COMANDO TEST (dopo il deploy, prova: !ping) ----------
@bot.command(name="ping")
async def ping(ctx):
    await ctx.reply(f"Pong! 🎟️ Latenza: {round(bot.latency * 1000)}ms")

# ---------- AVVIO (variabili passate da Render, mai scritte nel codice) ----------
TOKEN = os.environ["MTU4NzUxMjQ0ODE5MjM0ODIwMg.GpmItT.Y88LP8mlbQgb0lFSALLPoDX3FBH0QZamzIXwXo"]
GUILD_ID = int(os.environ["1587468931457622184"])

if __name__ == "__main__":
    bot.run(TOKEN)
