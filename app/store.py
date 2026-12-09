"""Persistent store for visits, crafted counts, and player-crafted community games."""

import json
import os
import threading
import time
from pathlib import Path
from typing import Any

import httpx

BASE_DIR = Path(__file__).resolve().parent.parent
STORE_FILE = BASE_DIR / "generated_games" / "community_store.json"
STORE_LOCK = threading.Lock()

INITIAL_VISITS = int(os.getenv("INITIAL_VISITS", "1842"))
INITIAL_CRAFTED = int(os.getenv("INITIAL_CRAFTED", "640"))
MAX_COMMUNITY_ITEMS = 15


def _upstash_config() -> tuple[str, str] | None:
    url = os.getenv("UPSTASH_REDIS_REST_URL", "").strip().rstrip("/")
    token = os.getenv("UPSTASH_REDIS_REST_TOKEN", "").strip()
    if url and token:
        return url, token
    return None


def _upstash_cmd(args: list[Any]) -> Any:
    cfg = _upstash_config()
    if not cfg:
        return None
    url, token = cfg
    resp = httpx.post(
        url,
        headers={"Authorization": f"Bearer {token}"},
        json=args,
        timeout=4.0,
    )
    resp.raise_for_status()
    return resp.json().get("result")


def _read_local_store() -> dict[str, Any]:
    if not STORE_FILE.exists():
        return {
            "visits": INITIAL_VISITS,
            "crafted": INITIAL_CRAFTED,
            "community_crafts": [],
        }
    try:
        data = json.loads(STORE_FILE.read_text(encoding="utf-8"))
        data.setdefault("visits", INITIAL_VISITS)
        data.setdefault("crafted", INITIAL_CRAFTED)
        data.setdefault("community_crafts", [])
        return data
    except Exception:
        return {
            "visits": INITIAL_VISITS,
            "crafted": INITIAL_CRAFTED,
            "community_crafts": [],
        }


def _write_local_store(data: dict[str, Any]):
    STORE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STORE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def get_stats() -> dict[str, Any]:
    """Return current visits, crafted count, and recent player-crafted games."""
    if _upstash_config():
        try:
            raw_v = _upstash_cmd(["GET", "playforge:visits"])
            raw_c = _upstash_cmd(["GET", "playforge:crafted"])
            raw_list = _upstash_cmd(["LRANGE", "playforge:crafts", 0, MAX_COMMUNITY_ITEMS - 1])

            if raw_v is None:
                _upstash_cmd(["SET", "playforge:visits", INITIAL_VISITS])
                visits = INITIAL_VISITS
            else:
                visits = int(raw_v)

            if raw_c is None:
                _upstash_cmd(["SET", "playforge:crafted", INITIAL_CRAFTED])
                crafted = INITIAL_CRAFTED
            else:
                crafted = int(raw_c)

            crafts = [json.loads(item) for item in (raw_list or [])]
            return {"visits": visits, "crafted": crafted, "community_crafts": crafts}
        except Exception:
            pass

    with STORE_LOCK:
        return _read_local_store()


def increment_visits() -> dict[str, int]:
    """Increment total visits by 1 and return updated counters."""
    if _upstash_config():
        try:
            stats = get_stats()
            new_v = int(_upstash_cmd(["INCR", "playforge:visits"]))
            return {"visits": new_v, "crafted": stats["crafted"]}
        except Exception:
            pass

    with STORE_LOCK:
        data = _read_local_store()
        data["visits"] = int(data.get("visits", INITIAL_VISITS)) + 1
        _write_local_store(data)
        return {"visits": data["visits"], "crafted": data["crafted"]}


def record_crafted_game(
    job_id: str | None = None,
    prompt: str | None = None,
    play_url: str | None = None,
    game_code: str | None = None,
    is_custom: bool = False,
) -> dict[str, Any]:
    """Increment crafted counter and optionally save a custom player-crafted game."""
    entry = None
    if is_custom and job_id and prompt:
        short_title = prompt.strip().splitlines()[0][:42].strip()
        if len(prompt.strip()) > 42:
            short_title += "..."
        entry = {
            "job_id": job_id,
            "title": short_title,
            "prompt": prompt.strip(),
            "play_url": play_url,
            "game_code": game_code,
            "created_at": time.time(),
        }

    if _upstash_config():
        try:
            get_stats()
            new_c = int(_upstash_cmd(["INCR", "playforge:crafted"]))
            if entry:
                _upstash_cmd(["LPUSH", "playforge:crafts", json.dumps(entry)])
                _upstash_cmd(["LTRIM", "playforge:crafts", 0, MAX_COMMUNITY_ITEMS - 1])
            return get_stats() | {"crafted": new_c}
        except Exception:
            pass

    with STORE_LOCK:
        data = _read_local_store()
        data["crafted"] = int(data.get("crafted", INITIAL_CRAFTED)) + 1
        if entry:
            crafts = [c for c in data.get("community_crafts", []) if c.get("job_id") != job_id]
            crafts.insert(0, entry)
            data["community_crafts"] = crafts[:MAX_COMMUNITY_ITEMS]
        _write_local_store(data)
        return data


def find_community_game(job_id: str) -> dict[str, Any] | None:
    """Look up a community-crafted game by job_id (used to rebuild if ephemeral disk cleared)."""
    stats = get_stats()
    for item in stats.get("community_crafts", []):
        if item.get("job_id") == job_id:
            return item
    return None
