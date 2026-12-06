"""
Cliente de IA con cadena de respaldo.

Prueba los proveedores en orden y usa el primero que responda. Todos hablan el
formato "OpenAI chat completions", así que basta con requests (sin SDK).

Configura AL MENOS UNA clave como variable de entorno en Render:
  GROQ_API_KEY         https://console.groq.com
  GEMINI_API_KEY       https://aistudio.google.com
  OPENROUTER_API_KEY   https://openrouter.ai

Los nombres de modelo cambian con frecuencia. Si un proveedor responde 404 o
"model not found", cambia su variable *_MODEL (ej. GROQ_MODEL) sin tocar el código.
NUNCA escribas claves dentro del código ni las subas al repositorio.
"""
import logging
import os

import requests

log = logging.getLogger("ia")

# (nombre, url base, variable de la clave, variable del modelo, modelo por defecto)
PROVEEDORES = [
    ("groq", "https://api.groq.com/openai/v1",
     "GROQ_API_KEY", "GROQ_MODEL", "openai/gpt-oss-120b"),
    ("gemini", "https://generativelanguage.googleapis.com/v1beta/openai",
     "GEMINI_API_KEY", "GEMINI_MODEL", "gemini-2.5-flash"),
    ("openrouter", "https://openrouter.ai/api/v1",
     "OPENROUTER_API_KEY", "OPENROUTER_MODEL", "nvidia/nemotron-3-super-120b-a12b:free"),
]

SISTEMA_POR_DEFECTO = "Eres un asistente útil y conciso. Responde en el idioma del usuario."


def configurados():
    """Nombres de los proveedores que tienen clave configurada."""
    return [p[0] for p in PROVEEDORES if os.getenv(p[2], "").strip()]


def preguntar(mensaje, historial=None, sistema=SISTEMA_POR_DEFECTO, max_tokens=800):
    """Devuelve {"proveedor", "modelo", "respuesta"} o lanza RuntimeError."""
    mensajes = [{"role": "system", "content": sistema}]
    mensajes += historial or []
    mensajes.append({"role": "user", "content": mensaje})

    intentados = 0
    errores = []
    for nombre, base, var_clave, var_modelo, modelo_def in PROVEEDORES:
        clave = os.getenv(var_clave, "").strip()
        if not clave:
            continue
        intentados += 1
        modelo = os.getenv(var_modelo, modelo_def)
        try:
            r = requests.post(
                f"{base}/chat/completions",
                headers={"Authorization": f"Bearer {clave}"},
                json={"model": modelo, "messages": mensajes, "max_tokens": max_tokens},
                timeout=45,
            )
            r.raise_for_status()
            texto = r.json()["choices"][0]["message"]["content"]
            return {"proveedor": nombre, "modelo": modelo, "respuesta": texto}
        except Exception as e:  # noqa: BLE001
            # No se registra la cabecera ni la clave, solo el tipo de error.
            errores.append(f"{nombre}: {type(e).__name__}")
            log.warning("Proveedor %s falló (%s). Probando el siguiente.", nombre, type(e).__name__)

    if intentados == 0:
        raise RuntimeError("No hay ninguna clave de IA configurada.")
    raise RuntimeError("Ningún proveedor respondió: " + ", ".join(errores))
