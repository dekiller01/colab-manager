---
title: Bucle 24/7
emoji: 🔁
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# Bucle 24/7 (Render + Hugging Face Spaces)

Dos nodos con el mismo código que se hacen ping mutuamente, más un vigilante
externo que rompe el bloqueo si ambos se duermen.

```
   Vigilante externo (cron-job.org / UptimeRobot, cada 5 min)
        │                                   │
        ▼                                   ▼
   Nodo A (Render)  ◄── ping cada ~10 min ──►  Nodo B (HF Space)
```

> Los planes gratuitos cambian. Antes de empezar, comprueba que Render y
> Hugging Face Spaces sigan ofreciendo hardware gratuito.

## Archivos

- `app.py` – servidor, bucle de ping y arranque de la tarea.
- `tarea.py` – aquí pones tu bot / IA / tarea real.
- `Dockerfile`, `requirements.txt` – despliegue.

## Pasos (todo desde el navegador del móvil)

### 1. Subir el código a GitHub
1. Crea un repositorio nuevo (público o privado).
2. Usa **Add file → Create new file** para cada archivo de esta carpeta
   y pega su contenido. `README.md` también (el bloque `---` del inicio
   lo necesita Hugging Face).

### 2. Nodo A en Render
1. En render.com: **New → Web Service** y conecta el repositorio.
2. **Language/Runtime: Docker**. **Instance type: Free**.
3. En **Environment** añade:
   - `SERVICE_NAME` = `A`
   - `PEER_URL` = (la URL del nodo B; la pones en el paso 4)
4. Crea el servicio y copia su URL (`https://xxxx.onrender.com`).

### 3. Nodo B en Hugging Face Spaces
1. En huggingface.co: **New Space**, SDK **Docker**, hardware **CPU basic (free)**.
2. Sube los mismos archivos (o conéctalo al repo de GitHub).
3. En **Settings → Variables and secrets** añade:
   - `SERVICE_NAME` = `B`
   - `PEER_URL` = la URL de Render del paso 2
4. Copia la URL directa del Space. Tiene la forma
   `https://usuario-nombre.hf.space`.

### 4. Cerrar el bucle
Vuelve a Render → Environment y pon `PEER_URL` = URL del Space. Se reinicia solo.

### 5. Vigilante externo (la raíz del bucle)
En **cron-job.org** o **UptimeRobot** (gratis) crea dos monitores,
uno por URL, cada 5 minutos. Así, si ambos nodos se duermen a la vez,
el vigilante los despierta y el bucle se retoma.

Opcional: un tercer vigilante con GitHub Actions (workflow programado
que haga `curl` a ambas URLs). Ojo: GitHub desactiva los workflows
programados si el repositorio queda sin actividad durante semanas.

## Comprobar que funciona

Abre `https://TU-URL/status` en cada nodo. Debes ver `pings_ok` subiendo y
`ultimo_ping_recibido` reciente. Si `pings_fallidos` sube sin parar, revisa
que `PEER_URL` sea correcta y completa (con `https://`).

## Límites a tener en cuenta

- No hay garantía de 100 % de uptime: las plataformas pueden reiniciar
  contenedores o cambiar sus planes.
- El disco es efímero: usa una base de datos externa gratuita
  (Supabase, Neon, MongoDB Atlas) para guardar estado.
- Respeta los términos de cada plataforma y no uses el bucle para
  tareas que los incumplan (minería, abuso de recursos, etc.).
