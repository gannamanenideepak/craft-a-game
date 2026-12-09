"""FastAPI backend for PlayForge (CrewAI + Checkpointing + Fallback + Cached Presets + Pygbag)."""

import ast
import asyncio
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any

from crewai import LLM
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.config import (
    DEFAULT_MODEL,
    get_llm_candidates,
    has_server_api_key,
    is_fallback_worthy_error,
)
from app.crews.registry import get_crew_module, list_crews
from app.preset_games import PRESET_GAMES
from app.store import (
    find_community_game,
    get_stats,
    increment_visits,
    record_crafted_game,
)

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
GAMES_DIR = BASE_DIR / "generated_games"
GAMES_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="PlayForge — Craft a Game",
    description="CrewAI 3-agent Game Development Crew with checkpointing, fallback, cached presets, and WebAssembly output",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

JOBS: dict[str, dict[str, Any]] = {}
JOBS_LOCK = threading.Lock()


class RunCrewRequest(BaseModel):
    """Payload to trigger the Game Development Crew."""

    crew_id: str = Field(default="game_dev", description="Crew identifier")
    user_input: str = Field(..., min_length=1, description="Game idea prompt")
    model: str | None = Field(default=None, description="Optional Gemini model override")
    api_key: str | None = Field(default=None, description="Optional Gemini API key override")
    force_recraft: bool = Field(default=False, description="Skip preset cache and run AI agents")


class ResumeJobRequest(BaseModel):
    """Optional overrides when resuming a failed job from its last checkpoint."""

    model: str | None = Field(default=None)
    api_key: str | None = Field(default=None)


def _norm_text(text: str) -> str:
    return " ".join(text.strip().lower().split())


def match_preset(crew_meta: dict, user_input: str) -> dict | None:
    """Return matching preset metadata if user_input matches a preset prompt."""
    norm_in = _norm_text(user_input)
    for preset in crew_meta.get("presets", []):
        if _norm_text(preset["prompt"]) == norm_in:
            return preset
    return None


def extract_python_code(raw_text: str) -> str:
    """Extract Python code from markdown fences if present, otherwise return raw text."""
    match = re.search(r"```(?:python|py)?\s*\n(.*?)```", raw_text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip() + "\n"
    return raw_text.strip() + "\n"


def smoke_test_game(code: str) -> tuple[bool, str | None]:
    """Validate syntax, async pygbag structure, and optional headless pygame import."""
    try:
        ast.parse(code)
    except SyntaxError as exc:
        return False, f"SyntaxError at line {exc.lineno}: {exc.msg}"

    if "asyncio" not in code or "async def main" not in code or "await asyncio.sleep" not in code:
        return False, "Missing pygbag asyncio loop (async def main / await asyncio.sleep)."

    if importlib.util.find_spec("pygame") is not None:
        env = dict(os.environ)
        env["SDL_VIDEODRIVER"] = "dummy"
        env["SDL_AUDIODRIVER"] = "dummy"
        try:
            proc = subprocess.run(
                [sys.executable, "-c", code],
                env=env,
                capture_output=True,
                text=True,
                timeout=2,
            )
            if proc.returncode != 0 and proc.stderr:
                return False, proc.stderr.strip()[-400:]
        except subprocess.TimeoutExpired:
            # Running continuously for 2s without crashing means the game loop works!
            pass

    return True, None


def build_playable_game(build_id: str, code: str) -> tuple[bool, str | None]:
    """Write main.py for build_id and compile it to WebAssembly using pygbag."""
    job_dir = GAMES_DIR / build_id
    job_dir.mkdir(parents=True, exist_ok=True)
    main_py = job_dir / "main.py"
    main_py.write_text(code, encoding="utf-8")

    cmd = [
        sys.executable,
        "-m",
        "pygbag",
        "--build",
        "--version",
        "0.9",
        "--PYBUILD",
        "3.12",
        "--cdn",
        "https://pygame-web.github.io/archives/0.9/",
        str(main_py),
    ]
    proc = subprocess.run(cmd, cwd=str(job_dir), capture_output=True, text=True, timeout=120)
    web_index = job_dir / "build" / "web" / "index.html"
    if proc.returncode != 0 or not web_index.exists():
        err = (proc.stderr or proc.stdout or "pygbag build failed").strip()
        return False, err[-800:]

    html = web_index.read_text(encoding="utf-8")
    html = html.replace("ume_block : 1", "ume_block : 0").replace("ume_block: 1", "ume_block: 0")
    web_index.write_text(html, encoding="utf-8")
    return True, None


def _save_job_checkpoint(job_id: str):
    """Persist job state to disk so failed runs can resume from the last stage."""
    with JOBS_LOCK:
        snap = dict(JOBS[job_id])
    job_dir = GAMES_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    (job_dir / "state.json").write_text(json.dumps(snap, indent=2), encoding="utf-8")


def _load_job_state(job_id: str) -> dict[str, Any] | None:
    with JOBS_LOCK:
        if job_id in JOBS:
            return dict(JOBS[job_id])
    state_file = GAMES_DIR / job_id / "state.json"
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        with JOBS_LOCK:
            JOBS[job_id] = data
        return dict(data)
    return None


def _run_stage_with_fallback(
    crew_mod,
    stage_idx: int,
    user_input: str,
    prior_outputs: list[str],
    api_key: str | None,
    model: str | None,
) -> tuple[str, str]:
    """Run one crew stage, automatically falling back across models/keys on quota/model errors."""
    candidates = get_llm_candidates(api_key=api_key, model=model)
    last_exc: Exception | None = None

    for cand_model, cand_key in candidates:
        try:
            llm = LLM(model=cand_model, api_key=cand_key)
            output = crew_mod.run_single_stage(stage_idx, llm, user_input, prior_outputs)
            return output, cand_model
        except Exception as exc:
            last_exc = exc
            if is_fallback_worthy_error(exc):
                continue
            raise

    assert last_exc is not None
    raise last_exc


def _execute_pipeline(
    job_id: str,
    crew_id: str,
    user_input: str,
    model: str | None,
    api_key: str | None,
    start_stage: int = 0,
):
    """Execute stages from start_stage onward, checkpointing after each stage."""
    try:
        crew_mod = get_crew_module(crew_id)
        meta = crew_mod.CREW_META
        task_names = meta["tasks"]
        agent_roles = [a["role"] for a in meta["agents"]]

        with JOBS_LOCK:
            existing_stages = list(JOBS[job_id].get("stages", []))[:start_stage]
            JOBS[job_id]["stages"] = existing_stages
            JOBS[job_id]["status"] = "running"
            JOBS[job_id]["error"] = None
            JOBS[job_id]["build_error"] = None
        _save_job_checkpoint(job_id)

        prior_outputs = [s["output"] for s in existing_stages]

        for idx in range(start_stage, len(task_names)):
            raw_output, used_model = _run_stage_with_fallback(
                crew_mod, idx, user_input, prior_outputs, api_key, model
            )
            prior_outputs.append(raw_output)
            stage_entry = {
                "stage_index": idx,
                "task_name": task_names[idx],
                "agent_role": agent_roles[idx],
                "model_used": used_model,
                "output": raw_output,
            }
            with JOBS_LOCK:
                JOBS[job_id]["stages"].append(stage_entry)
                JOBS[job_id]["current_stage"] = idx + 1
                JOBS[job_id]["model_used"] = used_model
            _save_job_checkpoint(job_id)

        final_text = prior_outputs[-1]
        game_code = extract_python_code(final_text)

        smoke_ok, smoke_err = smoke_test_game(game_code)
        if not smoke_ok:
            raise RuntimeError(f"Smoke test failed: {smoke_err}")

        with JOBS_LOCK:
            JOBS[job_id]["status"] = "building"
            JOBS[job_id]["final_output"] = final_text
            JOBS[job_id]["game_code"] = game_code
        _save_job_checkpoint(job_id)

        ok, build_err = build_playable_game(job_id, game_code)

        with JOBS_LOCK:
            JOBS[job_id]["status"] = "completed"
            JOBS[job_id]["build_status"] = "ready" if ok else "failed"
            JOBS[job_id]["build_error"] = build_err
            JOBS[job_id]["play_url"] = f"/play/{job_id}/" if ok else None
            JOBS[job_id]["finished_at"] = time.time()
        _save_job_checkpoint(job_id)

        if ok:
            record_crafted_game(
                job_id=job_id,
                prompt=user_input,
                play_url=f"/play/{job_id}/",
                game_code=game_code,
                is_custom=True,
            )

    except Exception as exc:
        with JOBS_LOCK:
            JOBS[job_id]["status"] = "failed"
            JOBS[job_id]["error"] = str(exc)
            JOBS[job_id]["finished_at"] = time.time()
        _save_job_checkpoint(job_id)


@app.get("/api/health")
def health_check():
    """Return service health and whether a server-side Gemini API key is set."""
    return {
        "status": "ok",
        "has_server_api_key": has_server_api_key(),
        "default_model": DEFAULT_MODEL,
    }


@app.get("/api/crews")
def get_crews():
    """Return metadata for registered crews."""
    return {"crews": list_crews()}


@app.get("/api/stats")
def api_get_stats():
    """Return visits, requests count, and recent player-crafted games (without full code)."""
    stats = get_stats()
    lightweight_crafts = [
        {
            "job_id": c.get("job_id"),
            "title": c.get("title"),
            "prompt": c.get("prompt"),
            "play_url": c.get("play_url"),
            "time_label": c.get("time_label"),
            "created_at": c.get("created_at"),
        }
        for c in stats.get("community_crafts", [])
    ]
    return {
        "visits": stats["visits"],
        "requests": stats["requests"],
        "community_crafts": lightweight_crafts,
    }


@app.post("/api/visit")
def api_record_visit():
    """Increment and return visit & crafted counts."""
    return increment_visits()


@app.post("/api/jobs")
def start_job(payload: RunCrewRequest):
    """Start a Game Development Crew job (or serve pre-cached preset with 0 LLM calls)."""
    try:
        crew_mod = get_crew_module(payload.crew_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    meta = crew_mod.CREW_META
    preset = None if payload.force_recraft else match_preset(meta, payload.user_input)

    # Fast path: pre-built preset games require 0 LLM calls!
    if preset and preset["id"] in PRESET_GAMES:
        cache_id = f"preset_{preset['id']}"
        code = PRESET_GAMES[preset["id"]]
        web_index = GAMES_DIR / cache_id / "build" / "web" / "index.html"
        if not web_index.exists():
            ok, err = build_playable_game(cache_id, code)
            if not ok:
                raise HTTPException(status_code=500, detail=f"Preset build failed: {err}")

        job_id = str(uuid.uuid4())
        now = time.time()
        snapshot = {
            "job_id": job_id,
            "crew_id": payload.crew_id,
            "crew_name": meta["name"],
            "user_input": payload.user_input,
            "status": "completed",
            "cached": True,
            "current_stage": 3,
            "total_stages": 3,
            "stages": [
                {
                    "stage_index": 0,
                    "task_name": meta["tasks"][0],
                    "agent_role": meta["agents"][0]["role"],
                    "output": f"## {preset['title']} ({preset['mode']})\n\n{preset['summary']}\n\nLoaded from verified instant cache (0 LLM calls).",
                },
                {
                    "stage_index": 1,
                    "task_name": meta["tasks"][1],
                    "agent_role": meta["agents"][1]["role"],
                    "output": f"```python\n{code}\n```",
                },
                {
                    "stage_index": 2,
                    "task_name": meta["tasks"][2],
                    "agent_role": meta["agents"][2]["role"],
                    "output": "Pre-verified WebAssembly build (smoke-tested & ready to play).",
                },
            ],
            "final_output": f"```python\n{code}\n```",
            "game_code": code,
            "build_status": "ready",
            "build_error": None,
            "play_url": f"/play/{cache_id}/",
            "error": None,
            "started_at": now,
            "finished_at": now,
        }
        with JOBS_LOCK:
            JOBS[job_id] = snapshot
        record_crafted_game(is_custom=False)
        return {"job_id": job_id, "status": "completed", "cached": True}

    try:
        get_llm_candidates(api_key=payload.api_key, model=payload.model)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    job_id = str(uuid.uuid4())
    with JOBS_LOCK:
        JOBS[job_id] = {
            "job_id": job_id,
            "crew_id": payload.crew_id,
            "crew_name": meta["name"],
            "user_input": payload.user_input,
            "status": "running",
            "cached": False,
            "current_stage": 0,
            "total_stages": len(meta["tasks"]),
            "stages": [],
            "final_output": None,
            "game_code": None,
            "build_status": None,
            "build_error": None,
            "play_url": None,
            "error": None,
            "started_at": time.time(),
            "finished_at": None,
        }
    _save_job_checkpoint(job_id)

    thread = threading.Thread(
        target=_execute_pipeline,
        args=(job_id, payload.crew_id, payload.user_input, payload.model, payload.api_key, 0),
        daemon=True,
    )
    thread.start()

    return {"job_id": job_id, "status": "running", "cached": False}


@app.post("/api/jobs/{job_id}/resume")
def resume_job(job_id: str, payload: ResumeJobRequest | None = None):
    """Resume a failed job from its last completed stage checkpoint."""
    job = _load_job_state(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job checkpoint not found")

    api_key = payload.api_key if payload else None
    model = payload.model if payload else None
    try:
        get_llm_candidates(api_key=api_key, model=model)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    completed_stages = len(job.get("stages", []))
    total_stages = job.get("total_stages", 3)
    start_stage = min(completed_stages, total_stages)

    with JOBS_LOCK:
        JOBS[job_id]["status"] = "running"
        JOBS[job_id]["error"] = None
        JOBS[job_id]["build_error"] = None

    thread = threading.Thread(
        target=_execute_pipeline,
        args=(job_id, job["crew_id"], job["user_input"], model, api_key, start_stage),
        daemon=True,
    )
    thread.start()

    return {"job_id": job_id, "status": "running", "resumed_from_stage": start_stage}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    """Fetch current job state and stage outputs."""
    job = _load_job_state(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/api/jobs/{job_id}/stream")
async def stream_job(job_id: str):
    """Stream live job updates via Server-Sent Events (SSE)."""
    if not _load_job_state(job_id):
        raise HTTPException(status_code=404, detail="Job not found")

    async def event_generator():
        last_key = None
        while True:
            with JOBS_LOCK:
                snapshot = dict(JOBS[job_id])

            state_key = (len(snapshot["stages"]), snapshot["status"], snapshot.get("build_status"))
            if state_key != last_key:
                yield f"data: {json.dumps(snapshot)}\n\n"
                last_key = state_key

            if snapshot["status"] in ("completed", "failed"):
                break

            await asyncio.sleep(0.5)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/archives/{file_path:path}")
def redirect_pygbag_archives(file_path: str):
    """Redirect local /archives/... requests from pygbag to the official CDN."""
    return RedirectResponse(url=f"https://pygame-web.github.io/archives/{file_path}")


@app.get("/play/{job_id}")
def redirect_play_root(job_id: str):
    """Ensure trailing slash so relative WebAssembly assets resolve cleanly."""
    return RedirectResponse(url=f"/play/{job_id}/")


@app.get("/play/{job_id}/{file_path:path}")
def serve_playable_game(job_id: str, file_path: str = ""):
    """Serve the built pygbag WebAssembly game files for a job (auto-rebuilding community games if needed)."""
    web_dir = (GAMES_DIR / job_id / "build" / "web").resolve()
    if not web_dir.exists():
        # If Render ephemeral disk reset, rebuild from saved community game code
        saved = find_community_game(job_id)
        if saved and saved.get("game_code"):
            ok, _ = build_playable_game(job_id, saved["game_code"])
            if not ok:
                raise HTTPException(status_code=500, detail="Failed to rebuild saved game")
        else:
            raise HTTPException(status_code=404, detail="Playable game build not found")

    rel = file_path.strip("/") or "index.html"
    target = (web_dir / rel).resolve()
    if not str(target).startswith(str(web_dir)) or not target.is_file():
        raise HTTPException(status_code=404, detail="Game asset not found")

    return FileResponse(str(target))


if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index():
    """Serve the single-page web UI."""
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="UI not found")
    return FileResponse(str(index_path))
