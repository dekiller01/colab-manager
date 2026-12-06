"""
Base de datos externa (Postgres). Pensado para Neon, pero sirve cualquier Postgres.

Variable de entorno:
  DATABASE_URL   cadena de conexión, por ejemplo
                 postgresql://usuario:clave@host/dbname?sslmode=require

Guarda datos como pares clave -> JSON en la tabla "kv". Úsalo para todo lo que
no quieras perder cuando Render reinicie el contenedor.
"""
import os
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import Json


def disponible():
    """True si hay una DATABASE_URL configurada."""
    return bool(os.getenv("DATABASE_URL", "").strip())


@contextmanager
def _cursor():
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError("Falta DATABASE_URL")
    # Conexión corta: Neon se duerme tras unos minutos sin uso y despierta solo.
    con = psycopg2.connect(url, connect_timeout=20)
    try:
        with con:  # confirma (commit) al salir sin errores
            with con.cursor() as cur:
                yield cur
    finally:
        con.close()


def iniciar():
    """Crea la tabla si no existe."""
    with _cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS kv (
                clave TEXT PRIMARY KEY,
                valor JSONB NOT NULL,
                actualizado TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )


def guardar(clave, valor):
    """Guarda (o reemplaza) un valor serializable a JSON."""
    with _cursor() as cur:
        cur.execute(
            """
            INSERT INTO kv (clave, valor) VALUES (%s, %s)
            ON CONFLICT (clave) DO UPDATE
            SET valor = EXCLUDED.valor, actualizado = now()
            """,
            (clave, Json(valor)),
        )


def leer(clave, defecto=None):
    """Devuelve el valor guardado, o `defecto` si no existe."""
    with _cursor() as cur:
        cur.execute("SELECT valor FROM kv WHERE clave = %s", (clave,))
        fila = cur.fetchone()
    return fila[0] if fila else defecto
