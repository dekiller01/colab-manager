"""
Nodo del bucle 24/7.

El mismo código se despliega en dos plataformas (por ejemplo Render y
Hugging Face Spaces). Cada nodo:
  1. Responde en "/" (así el otro nodo y los vigilantes externos lo despiertan).
  2. Hace ping periódico a PEER_URL (el otro nodo) para mantenerlo despierto.
  3. Ejecuta tu tarea real (bot, IA, etc.) en un hilo aparte (ver tarea.py).

Variables de entorno:
  PEER_URL       URL completa del OTRO nodo (obligatoria para el bucle)
  SERVICE_NAME   Nombre para identificar este nodo (opcional)
  PING_INTERVAL  Segundos entre pings (por defecto 600 = 10 min)
  PORT           Lo define la plataforma (por defecto 7860)
"""
import logging
import os
import random
import threading
import time
from datetime import datetime, timezone

import requests
from flask import Flask, jsonify

import tarea

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("bucle")

app = Flask(__name__)

NAME = os.getenv("SERVICE_NAME", "nodo")
PEER_URL = os.getenv("PEER_URL", "").strip()
INTERVAL = int(os.getenv("PING_INTERVAL", "600"))


def ahora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


state = {
    "nombre": NAME,
    "arranque": ahora(),
    "ultimo_ping_recibido": None,
    "ultimo_ping_enviado_ok": None,
    "ultimo_error": None,
    "pings_ok": 0,
    "pings_fallidos": 0,
}


@app.route("/")
def raiz():
    # Cualquier visita (del par o de un vigilante) cuenta como "ping recibido".
    state["ultimo_ping_recibido"] = ahora()
    return "ok"


@app.route("/status")
def status():
    return jsonify(state)


def bucle_ping():
    """Hace ping al otro nodo cada INTERVAL segundos."""
    if not PEER_URL:
        log.warning("PEER_URL no definida: el bucle de ping no se activa.")
        return
    time.sleep(20)  # deja que el servidor termine de arrancar
    while True:
        espera = INTERVAL
        try:
            # timeout largo: un servicio dormido puede tardar ~30-60 s en despertar
            r = requests.get(PEER_URL, timeout=90, headers={"User-Agent": "bucle-24-7/1.0"})
            if r.status_code < 500:
                state["pings_ok"] += 1
                state["ultimo_ping_enviado_ok"] = ahora()
                log.info("Ping a %s -> %s", PEER_URL, r.status_code)
            else:
                raise RuntimeError(f"HTTP {r.status_code}")
        except Exception as e:  # noqa: BLE001
            state["pings_fallidos"] += 1
            state["ultimo_error"] = f"{ahora()} {e}"
            log.warning("Ping fallido: %s", e)
            espera = 60  # reintenta antes si falló
        time.sleep(espera + random.randint(0, 30))  # jitter para no sincronizar


def hilo_tarea():
    """Ejecuta tarea.main() y la reinicia si se cae."""
    while True:
        try:
            tarea.main()
        except Exception as e:  # noqa: BLE001
            log.exception("La tarea falló: %s", e)
        time.sleep(30)


_iniciado = False


def iniciar_hilos():
    global _iniciado
    if _iniciado:
        return
    _iniciado = True
    threading.Thread(target=bucle_ping, daemon=True, name="ping").start()
    threading.Thread(target=hilo_tarea, daemon=True, name="tarea").start()


# Se inician al importar el módulo (gunicorn con 1 worker).
iniciar_hilos()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "7860")))
