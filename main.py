import os
import sys
import random
import socket
import struct
import urllib.request
import asyncio
import http.server
import threading

import discord
from discord.ext import commands

# ======================================================================
# CONFIG — TUTTO dalle variabili d'ambiente di Render (mai nel codice)
# ======================================================================
TOKEN = os.environ.get("MTU4NzUxMjQ0ODE5MjM0ODIwMg.GpmItT.Y88LP8mlbQgb0lFSALLPoDX3FBH0QZamzIXwXo", "")
GUILD_ID = int(os.environ.get("1587468931457622184", "0"))  # 0 = non filtrato per server

if not TOKEN:
    print("MTU4NzUxMjQ0ODE5MjM0ODIwMg.GpmItT.Y88LP8mlbQgb0lFSALLPoDX3FBH0QZamzIXwXo")


# ======================================================================
# BOT
# ======================================================================
bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())


@bot.event
async def on_ready():
    print(f"✅ Bot online come {bot.user} (GUILD_ID={GUILD_ID})")
    bot.create_task(_pool_refresh_loop())


# ---------- REACTION ROOLS ----------
ROLE_MAP = [
    ("🇮🇹", "IT"),
    ("🇬🇧", "EN"),
    ("⚡", "VIP"),
    ("🔔", "Reminder"),
]


@bot.event
async def on_raw_reaction_add(payload):
    if not GUILD_ID or payload.guild_id != GUILD_ID:
        return
    channel = bot.get_channel(payload.channel_id)
    if not channel or channel.name != "roles":
        return

    emoji = str(payload.emoji)
    role_name = next((rn for e, rn in ROLE_MAP if e == emoji), None)
    if not role_name:
        return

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


# ======================================================================
# PROXY SOCKS5 — pool gestito da proxies.txt (o POOL_URL se vuoi tenerlo remoto)
# ======================================================================
POOL_URL = os.environ.get("POOL_URL", "")      # se vuoto: legge proxies.txt in locale
PROXY_CHECK_MINUTES = 30                        # ogni quanto ricontrolliamo la lista
_proxy_pool = []   # proxy che funzionano ORA (ip:porta)


def parse_proxies(raw):
    """Trasforma un blocco di testo 'ip:porta' in una lista di tuple."""
    out = []
    for line in raw.split("\n"):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        try:
            host, port = s.rsplit(":", 1)
            int(port)
            out.append((host, int(port)))
        except Exception:
            pass
    return out


def check_proxy(proxy):
    """Apre un tunnel SOCKS5 verso Google DNS e ritorna True se risponde."""
    try:
        host, port = proxy
        sock = socket.create_connection((host, port), timeout=10)
        sock.sendall(b"\x02\x01\x00")                      # handshake no-auth
        r = sock.recv(2)
        if len(r) < 2 or r[0] != 0x05:
            return False
        req = b"\x02\x01\x00" + b"\x01" + socket.inet_aton("8.8.8.8") + b"\x00\x35"
        sock.sendall(req)
        r = sock.recv(4)
        ok = len(r) >= 2 and r[1] == 0x00
        sock.close()
        return ok
    except Exception:
        return False


def load_pool_text():
    """Testo grezzo dei proxy: da POOL_URL (remoto) o dal file proxies.txt."""
    if POOL_URL:
        try:
            return urllib.request.urlopen(POOL_URL, timeout=20).read().decode()
        except Exception as e:
            print(f"❌ Non riesco a scaricare il pool da {POOL_URL}: {e}")
    with open("proxies.txt", "r") as f:
        return f.read()


def refresh_proxy_pool():
    global _proxy_pool
    candidates = parse_proxies(load_pool_text())
    alive = [p for p in candidates if check_proxy(p)]
    _proxy_pool = alive
    if alive:
        print(f"🟢 {len(alive)} proxy SOCKS5 funzionanti nel pool")
    else:
        print("⚠️ Nessun proxy vivo al momento (lista aggiornata?)")


async def _pool_refresh_loop():
    await bot.sleep(2)
    refresh_proxy_pool()
    while True:
        await asyncio.sleep(PROXY_CHECK_MINUTES * 60)
        refresh_proxy_pool()


# ---------- COMANDI ----------
@bot.command(name="ping")
async def ping(ctx):
    await ctx.reply(f"Pong! 🎟️ Latenza: {round(bot.latency * 1000)}ms")


@bot.command(name="proxies")
async def proxies_cmd(ctx):
    if not _proxy_pool:
        refresh_proxy_pool()
    n = len(_proxy_pool)
    sample = random.sample([f"{h}:{p}" for h, p in _proxy_pool], min(10, n)) if n else []
    embed = discord.Embed(
        title="🧭 Stato Proxy SOCKS5",
        description=(
            f"Proxy attivi nel pool: **{n}**\n"
            f"Ricontrolla ogni {PROXY_CHECK_MINUTES} minuti\n"
            f"Fonte: {'pool remoto (POOL_URL)' if POOL_URL else 'proxies.txt'}"
        ),
        color=0x2ecc71,
    )
    if sample:
        embed.add_field(name="Esempio", value="\n".join(sample), inline=False)
    await ctx.reply(embed=embed)


# ======================================================================
# HEALTH CHECK — tiene Render "felice" mentre il bot lavora
# ======================================================================
class HealthHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        pass  # niente log HTTP per non intasare stdout


if __name__ == "__main__":
    httpd = http.server.HTTPServer(
        ("0.0.0.0", int(os.environ.get("PORT", 10000))), HealthHandler
    )
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    if not TOKEN:
        print("⚠️ Il bot non parte senza token — sistemalo su Render e riprova")
    else:
        asyncio.run(bot.start(TOKEN))
