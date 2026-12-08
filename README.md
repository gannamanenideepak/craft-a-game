# Game Dev Multi-Agent Studio (CrewAI × Pygbag)

A FastAPI + Web UI platform where a 3-agent CrewAI pipeline turns a 2D game idea into a **live playable WebAssembly link** in the browser:

1. **Creative Game Designer** — Expands your idea into a structured Game Design Document.
2. **Senior Python Game Developer** — Writes a complete single-file Pygame script.
3. **QA Engineer & Code Reviewer** — Verifies and polishes the final `main.py` + play instructions.
4. **Pygbag Live Builder** — Compiles `main.py` to WebAssembly and serves it at `/play/<job_id>/` with an embedded browser player and shareable live link.

## Run Locally

```bash
cd /Users/deepakgannamaneni/Desktop/LLM_PROJECTS/Multi_agents
cp .env.example .env
# Add GEMINI_API_KEY in .env (or enter it in the UI)

.venv/bin/uvicorn app.main:app --reload --port 8000
```

Or expose it publicly right away with ngrok (after setting `NGROK_AUTHTOKEN` in `.env`):

```bash
.venv/bin/python run_ngrok.py
```

## Deploy (Docker / Render / Railway / Hugging Face Spaces)

- **Render:** Push to GitHub, create a **New Web Service**, select **Docker**, and set `GEMINI_API_KEY` (`render.yaml` is included).
- **Railway / Hugging Face Spaces:** Uses the included `Dockerfile` on port `8000`.
