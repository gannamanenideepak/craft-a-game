<div align="center">

```text
 ██████╗██████╗  █████╗ ███████╗████████╗     █████╗      ██████╗  █████╗ ███╗   ███╗███████╗
██╔════╝██╔══██╗██╔══██╗██╔════╝╚══██╔══╝    ██╔══██╗    ██╔════╝ ██╔══██╗████╗ ████║██╔════╝
██║     ██████╔╝███████║█████╗     ██║       ███████║    ██║  ███╗███████║██╔████╔██║█████╗  
██║     ██╔══██╗██╔══██║██╔══╝     ██║       ██╔══██║    ██║   ██║██╔══██║██║╚██╔╝██║██╔══╝  
╚██████╗██║  ██║██║  ██║██║        ██║       ██║  ██║    ╚██████╔╝██║  ██║██║ ╚═╝ ██║███████╗
 ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝        ╚═╝       ╚═╝  ╚═╝     ╚═════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝
```

### *Type a 2D game idea. Three AI agents design, code, QA-test, and compile it into a live playable browser link.*

[![Live Demo](https://img.shields.io/badge/PLAY_LIVE-aatagallu.onrender.com-5da935?style=for-the-badge)](https://aatagallu.onrender.com/)
[![CrewAI](https://img.shields.io/badge/Multi--Agent-CrewAI-9c6c41?style=for-the-badge)](https://www.crewai.com/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-0284c7?style=for-the-badge)](https://fastapi.tiangolo.com/)
[![Pygbag](https://img.shields.io/badge/WebAssembly-Pygbag-facc15?style=for-the-badge)](https://pygame-web.github.io/)

</div>

---

## Crafting Pipeline (How It Works)

```mermaid
flowchart LR
    A["Game Blueprint (Prompt)"] --> B["Stage 1: Creative Game Designer"]
    B --> C["Stage 2: Senior Pygame Developer"]
    C --> D["Stage 3: QA Engineer & Reviewer"]
    D --> E["Headless Smoke Test (ast + pygame)"]
    E --> F["Pygbag WebAssembly Build"]
    F --> G["Live Playable URL (/play/id/)"]
```

---

## Inventory & Features

| Slot | Feature | What It Does |
| :--- | :--- | :--- |
| **01** | **3-Agent CrewAI Workshop** | Sequential collaboration (`Designer` → `Developer` → `QA Tester`) with live SSE progress & segmented XP bar |
| **02** | **Live WebAssembly Link** | Compiles generated Pygame scripts via `pygbag` into a browser-playable `/play/<job_id>/` URL |
| **03** | **Instant Cached Hotbar (0 LLM Calls)** | 7 pre-verified arcade & AI games (`Brick Breaker`, `Flappy Bird`, `Tic-Tac-Toe`, `Connect 4`, `Air Hockey`, `Sudoku`, `Snake & Apple`) |
| **04** | **Checkpointing & Stage Resume** | Saves each stage to `state.json` so failed builds resume from the exact failed step instead of restarting |
| **05** | **Multi-Key & Model Fallback** | Automatic rotation across `GEMINI_API_KEYS` and fallback models (`3.5-flash-lite` → `2.5-flash-lite` → `2.5-flash`) |
| **06** | **Player Crafts Board & Stats** | Community notice board + live `Visits` / `Requests` counters with optional Upstash Redis persistence |
| **07** | **Sandbox Pixel World UI** | Day/Night cycle, 8-bit Web Audio sounds, pixel sword cursor, interactive ground mobs, and clickable sky birds |

---

## Tech Stack

- **Multi-Agent Orchestration:** CrewAI, Google Gemini (`gemini/gemini-3.5-flash-lite` + fallbacks)
- **Backend & Streaming:** Python 3.12, FastAPI, Uvicorn, Server-Sent Events (SSE)
- **Browser Runtime:** Pygame + Pygbag (WebAssembly)
- **Frontend:** Vanilla HTML5, CSS3 (pixel-art & bevels), JavaScript, Web Audio API
- **Persistence & Deployment:** Docker, Render, optional Upstash Redis REST API

---

## Run Locally

```bash
git clone https://github.com/gannamanenideepak/aatagallu.git
cd aatagallu

cp .env.example .env
# Add your GEMINI_API_KEY (or comma-separated GEMINI_API_KEYS) in .env

python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000** in your browser.

---

## Deploy on Render (Docker)

1. Push this repo to GitHub and create a **New Web Service** on Render using **Docker**.
2. Add Environment Variables:
   - `GEMINI_API_KEY` (or `GEMINI_API_KEYS` for comma-separated key rotation)
   - `GEMINI_MODEL=gemini/gemini-3.5-flash-lite`
   - *(Optional)* `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN` for persistent stats & community crafts.

---

<div align="center">
Built by <a href="https://github.com/gannamanenideepak">Deepak Gannamaneni</a> · Live at <a href="https://aatagallu.onrender.com/">https://aatagallu.onrender.com/</a>
</div>
