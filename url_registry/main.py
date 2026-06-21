"""
url_registry/main.py — NOVA URL Registry (deploy to Render.com free tier).

Solves the dynamic ngrok URL problem: Colab gets a new URL every session.
Colab POSTs its WSS URL here on startup; Android GETs it on launch.

Endpoints:
  GET  /server-url → {"url": "wss://xxxx.ngrok-free.app"}
  POST /server-url?url=wss://...  → {"ok": true}
  GET  /health     → {"status": "ok", "has_url": true/false}
"""

import os
from fastapi import FastAPI
import uvicorn

app = FastAPI(title="NOVA URL Registry")

# ponytail: in-memory is correct — only needs to survive between Colab POST and Android GET.
# Render free tier restarts reset it, but Colab re-registers on its own restart too.
_url: dict[str, str] = {"current": ""}


@app.get("/server-url")
def get_server_url():
    """Android calls this on launch to discover the current Colab WSS URL."""
    return {"url": _url["current"]}


@app.post("/server-url")
def set_server_url(url: str):
    """Colab calls this on startup to register its ngrok WSS URL."""
    _url["current"] = url
    print(f"[registry] Registered: {url}")
    return {"ok": True}


@app.get("/health")
def health():
    return {"status": "ok", "has_url": bool(_url["current"])}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
