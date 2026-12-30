"""The TensorFold tab's one route: the server's status routes are read here, so its key stays server-side."""

import asyncio
import json
import urllib.error
import urllib.request

from agent.secret_scope import get_secret
from fastapi import APIRouter

router = APIRouter()

# The provider's endpoint: TENSORFOLD_BASE_URL when set, else `tensorfold serve`'s loopback default.
DEFAULT_BASE_URL = "http://127.0.0.1:8080/v1"


def _root() -> str:
    base = (get_secret("TENSORFOLD_BASE_URL", "") or DEFAULT_BASE_URL).rstrip("/")
    return base[: -len("/v1")] if base.endswith("/v1") else base


def _get(path: str) -> dict:
    key = get_secret("TENSORFOLD_API_KEY", "") or ""
    req = urllib.request.Request(_root() + path, headers={"Authorization": f"Bearer {key}"} if key else {})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return {"ok": True, "body": json.load(r)}
    except urllib.error.HTTPError as e:
        hint = " (start the server with --dashboard)" if path == "/stats" and e.code == 404 else ""
        return {"ok": False, "error": f"{path}: HTTP {e.code}{hint}"}
    except (OSError, ValueError) as e:
        return {"ok": False, "error": f"{path}: {e}"}


@router.get("/summary")
async def summary():
    paths = ("/health", "/stats", "/v1/models", "/v1/load")
    health, stats, models, load = await asyncio.gather(*(asyncio.to_thread(_get, p) for p in paths))
    return {"server": _root(), "health": health, "stats": stats, "models": models, "load": load}
