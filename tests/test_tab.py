"""The dashboard tab's rows, rendered by node from a fake /summary body."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

GIB = 2**30
STATS = {
    "model": "local-model",
    "version": "1.3.8",
    "backend": "metal",
    "device": "Apple M5 Pro",
    "memory": {"active": 44 * GIB, "peak": 45 * GIB},
    "prompt_cache": {"bytes": 5 * GIB, "budget_bytes": 6 * GIB},
}


def rows(health, stats, load=None):
    if not shutil.which("node"):
        pytest.skip("node is not installed")
    body = {
        "server": "http://127.0.0.1:8080",
        "health": {"ok": True, "body": health},
        "stats": {"ok": True, "body": stats},
        "models": {"ok": True, "body": {"data": [{"id": "local-model", "context_length": 65536}]}},
        "load": {"ok": True, "body": load} if load else {"ok": False, "error": "/v1/load: HTTP 404"},
    }
    script = Path(__file__).with_name("tab.js")
    out = subprocess.run(["node", str(script)], input=json.dumps(body), capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_keyed_server_fills_the_model_box_from_stats():
    r = rows({"status": "ok"}, STATS, {"lanes": 4})
    assert r["served"] == "local-model"
    assert r["engine"] == "TensorFold 1.3.8 · metal · Apple M5 Pro"
    assert r["streams at once"] == "4"
    assert r["prompt cache"] == "5.0 GiB of 6.0 GiB"


def test_open_server_still_reads_health():
    health = {"status": "ok", "model": "m", "version": "1.2.3", "backend": "cuda", "device": "GB10", "max_batch_size": 8}
    r = rows(health, {"memory": {}})
    assert r["served"] == "m" and r["streams at once"] == "8"
    assert r["engine"] == "TensorFold 1.2.3 · cuda · GB10"
    assert "prompt cache" not in r
