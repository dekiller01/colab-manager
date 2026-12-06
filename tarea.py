"""
Aquí va tu tarea real (bot de Discord, IA, scraper, lo que sea).

app.py llama a main() en un hilo y la reinicia si falla.
Por defecto solo escribe un latido en el log, para comprobar que todo vive.

IMPORTANTE: el disco de Render/HF gratis es efímero. Guarda datos
importantes en una base de datos externa (Supabase, Neon, MongoDB Atlas).
"""
import logging
import time

log = logging.getLogger("tarea")


def main():
    while True:
        log.info("Latido de la tarea: sigo viva.")
        time.sleep(300)


# --- Ejemplo: bot de Discord -------------------------------------------
# 1) Añade "discord.py" a requirements.txt
# 2) Define la variable de entorno DISCORD_TOKEN en la plataforma
# 3) Sustituye main() por algo así:
#
# import os, discord
#
# def main():
#     intents = discord.Intents.default()
#     intents.message_content = True
#     client = discord.Client(intents=intents)
#
#     @client.event
#     async def on_message(msg):
#         if msg.author == client.user:
#             return
#         if msg.content == "!ping":
#             await msg.channel.send("pong")
#
#     client.run(os.environ["DISCORD_TOKEN"], log_handler=None)
# ------------------------------------------------------------------------
