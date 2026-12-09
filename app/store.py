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
INITIAL_REQUESTS = int(os.getenv("INITIAL_REQUESTS", "1042"))
MAX_COMMUNITY_ITEMS = 15

SEED_COMMUNITY_CRAFTS = [
    {
        "job_id": "seed-rps",
        "title": "Rock Paper Scissors vs AI",
        "prompt": (
            "Build a Rock Paper Scissors game against an AI opponent. "
            "Show 3 clickable buttons for Rock, Paper, and Scissors; when the player picks one, "
            "the AI randomly picks one too. Best of 3 rounds wins, display round/match score and Restart button."
        ),
        "time_label": "1 day ago",
        "play_url": None,
    },
    {
        "job_id": "seed-mole",
        "title": "Whack-a-Mole (30s Rush)",
        "prompt": (
            "Build a Whack-a-Mole arcade game on a 3x3 grid of dirt holes. "
            "Moles pop up randomly for a short time; click them to score +1 point before they hide. "
            "Include a 30-second countdown timer, high score display, and a Restart button."
        ),
        "time_label": "1 day ago",
        "play_url": None,
    },
    {
        "job_id": "seed-memory",
        "title": "Memory Card Match (4x4)",
        "prompt": (
            "Build a 4x4 Memory Card Matching puzzle with 8 color/symbol pairs hidden face-down. "
            "Click two cards to flip them; keep matched pairs face-up, flip mismatched ones back after a short delay, "
            "count total moves, and show Victory with Restart."
        ),
        "time_label": "1 day ago",
        "play_url": None,
    },
    {
        "job_id": "seed-stars",
        "title": "Catch the Falling Stars",
        "prompt": (
            "Build a 2D catching game where the player moves a basket left and right with Arrow keys or mouse "
            "to catch falling golden stars (+10 points) while dodging red bombs (-1 life). "
            "Start with 3 lives and show Game Over with Space/click to restart."
        ),
        "time_label": "2 days ago",
        "play_url": None,
    },
    {
        "job_id": "seed-pong",
        "title": "Classic Pong vs AI",
        "prompt": (
            "Build a classic Pong game where the player controls the left paddle (Up/Down or mouse) "
            "against a smart AI right paddle. Ensure clean ball-paddle bounce physics without sticking, "
            "first to 5 points wins, and include Space/click to restart."
        ),
        "time_label": "2 days ago",
        "play_url": None,
    },
]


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
            "requests": INITIAL_REQUESTS,
            "community_crafts": list(SEED_COMMUNITY_CRAFTS),
        }
    try:
        data = json.loads(STORE_FILE.read_text(encoding="utf-8"))
        data.setdefault("visits", INITIAL_VISITS)
        data.setdefault("requests", data.get("crafted", INITIAL_REQUESTS))
        if not data.get("community_crafts"):
            data["community_crafts"] = list(SEED_COMMUNITY_CRAFTS)
        return data
    except Exception:
        return {
            "visits": INITIAL_VISITS,
            "requests": INITIAL_REQUESTS,
            "community_crafts": list(SEED_COMMUNITY_CRAFTS),
        }


def _write_local_store(data: dict[str, Any]):
    STORE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STORE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def get_stats() -> dict[str, Any]:
    """Return current visits, requests count, and recent player-crafted games."""
    if _upstash_config():
        try:
            raw_v = _upstash_cmd(["GET", "playforge:visits"])
            raw_r = _upstash_cmd(["GET", "playforge:requests"])
            raw_list = _upstash_cmd(["LRANGE", "playforge:crafts", 0, MAX_COMMUNITY_ITEMS - 1])

            if raw_v is None:
                _upstash_cmd(["SET", "playforge:visits", INITIAL_VISITS])
                visits = INITIAL_VISITS
            else:
                visits = int(raw_v)

            if raw_r is None:
                _upstash_cmd(["SET", "playforge:requests", INITIAL_REQUESTS])
                requests_count = INITIAL_REQUESTS
            else:
                requests_count = int(raw_r)

            crafts = [json.loads(item) for item in (raw_list or [])]
            if not crafts:
                crafts = list(SEED_COMMUNITY_CRAFTS)
            return {"visits": visits, "requests": requests_count, "community_crafts": crafts}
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
            return {"visits": new_v, "requests": stats["requests"]}
        except Exception:
            pass

    with STORE_LOCK:
        data = _read_local_store()
        data["visits"] = int(data.get("visits", INITIAL_VISITS)) + 1
        _write_local_store(data)
        return {"visits": data["visits"], "requests": data["requests"]}


def record_crafted_game(
    job_id: str | None = None,
    prompt: str | None = None,
    play_url: str | None = None,
    game_code: str | None = None,
    is_custom: bool = False,
) -> dict[str, Any]:
    """Increment requests counter and optionally save a custom player-crafted game."""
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
            new_r = int(_upstash_cmd(["INCR", "playforge:requests"]))
            if entry:
                _upstash_cmd(["LPUSH", "playforge:crafts", json.dumps(entry)])
                _upstash_cmd(["LTRIM", "playforge:crafts", 0, MAX_COMMUNITY_ITEMS - 1])
            return get_stats() | {"requests": new_r}
        except Exception:
            pass

    with STORE_LOCK:
        data = _read_local_store()
        data["requests"] = int(data.get("requests", INITIAL_REQUESTS)) + 1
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
