"""FastAPI backend for Multi-Agent Game Studio (CrewAI + Pygbag Live Link)."""

import asyncio
import json
import re
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.config import DEFAULT_MODEL, create_llm, has_server_api_key
from app.crews.registry import get_crew_module, list_crews

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
GAMES_DIR = BASE_DIR / "generated_games"
GAMES_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Multi-Agent Game Studio",
    description="CrewAI 3-agent Game Development Crew with live playable WebAssembly output",
    version="2.0.0",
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


def extract_python_code(raw_text: str) -> str:
    """Extract Python code from markdown fences if present, otherwise return raw text."""
    match = re.search(r"```(?:python|py)?\s*\n(.*?)```", raw_text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip() + "\n"
    return raw_text.strip() + "\n"


def build_playable_game(job_id: str, code: str) -> tuple[bool, str | None]:
    """Write main.py for the job and compile it to WebAssembly using pygbag."""
    job_dir = GAMES_DIR / job_id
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

    # Disable pygbag's media-click blocker so the game renders immediately
    html = web_index.read_text(encoding="utf-8")
    html = html.replace("ume_block : 1", "ume_block : 0").replace("ume_block: 1", "ume_block: 0")
    web_index.write_text(html, encoding="utf-8")
    return True, None


def _run_crew_job(job_id: str, crew_id: str, user_input: str, model: str | None, api_key: str | None):
    """Execute the CrewAI pipeline and build the live playable game URL."""
    try:
        crew_mod = get_crew_module(crew_id)
        meta = crew_mod.CREW_META
        llm = create_llm(api_key=api_key, model=model)

        stage_outputs: list[dict[str, Any]] = []
        task_names = meta["tasks"]
        agent_roles = [a["role"] for a in meta["agents"]]

        def on_task_complete(task_output):
            idx = len(stage_outputs)
            stage_outputs.append(
                {
                    "stage_index": idx,
                    "task_name": task_names[idx] if idx < len(task_names) else f"Stage {idx + 1}",
                    "agent_role": agent_roles[idx] if idx < len(agent_roles) else "Agent",
                    "output": getattr(task_output, "raw", str(task_output)),
                }
            )
            with JOBS_LOCK:
                if job_id in JOBS:
                    JOBS[job_id]["stages"] = list(stage_outputs)
                    JOBS[job_id]["current_stage"] = idx + 1

        crew = crew_mod.build_crew(llm=llm, task_callback=on_task_complete)
        inputs = {meta["input_key"]: user_input}
        result = crew.kickoff(inputs=inputs)
        final_text = getattr(result, "raw", str(result))
        game_code = extract_python_code(final_text)

        with JOBS_LOCK:
            if job_id in JOBS:
                JOBS[job_id]["status"] = "building"
                JOBS[job_id]["final_output"] = final_text
                JOBS[job_id]["game_code"] = game_code

        ok, build_err = build_playable_game(job_id, game_code)

        with JOBS_LOCK:
            if job_id in JOBS:
                JOBS[job_id]["status"] = "completed"
                JOBS[job_id]["build_status"] = "ready" if ok else "failed"
                JOBS[job_id]["build_error"] = build_err
                JOBS[job_id]["play_url"] = f"/play/{job_id}/" if ok else None
                JOBS[job_id]["finished_at"] = time.time()

    except Exception as exc:
        with JOBS_LOCK:
            if job_id in JOBS:
                JOBS[job_id]["status"] = "failed"
                JOBS[job_id]["error"] = str(exc)
                JOBS[job_id]["finished_at"] = time.time()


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


@app.post("/api/jobs")
def start_job(payload: RunCrewRequest):
    """Start a Game Development Crew job in the background."""
    try:
        crew_mod = get_crew_module(payload.crew_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        create_llm(api_key=payload.api_key, model=payload.model)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    job_id = str(uuid.uuid4())
    meta = crew_mod.CREW_META
    with JOBS_LOCK:
        JOBS[job_id] = {
            "job_id": job_id,
            "crew_id": payload.crew_id,
            "crew_name": meta["name"],
            "status": "running",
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

    thread = threading.Thread(
        target=_run_crew_job,
        args=(job_id, payload.crew_id, payload.user_input, payload.model, payload.api_key),
        daemon=True,
    )
    thread.start()

    return {"job_id": job_id, "status": "running"}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    """Fetch current job state and stage outputs."""
    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return dict(job)


@app.get("/api/jobs/{job_id}/stream")
async def stream_job(job_id: str):
    """Stream live job updates via Server-Sent Events (SSE)."""
    with JOBS_LOCK:
        if job_id not in JOBS:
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
    """Serve the built pygbag WebAssembly game files for a job."""
    web_dir = (GAMES_DIR / job_id / "build" / "web").resolve()
    if not web_dir.exists():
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
