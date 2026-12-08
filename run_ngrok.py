"""Start Multi-Agent Studio locally and expose it via an ngrok public URL."""

import os
import subprocess
import sys
import time
from dotenv import load_dotenv
from pyngrok import ngrok

load_dotenv()

PORT = int(os.getenv("PORT", "8000"))
TOKEN = os.getenv("NGROK_AUTHTOKEN", "").strip()

if not TOKEN:
    raise SystemExit("NGROK_AUTHTOKEN is not set in .env")

ngrok.set_auth_token(TOKEN)

server = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", str(PORT)]
)

time.sleep(2)
tunnel = ngrok.connect(PORT)
print(f"\nMulti-Agent Studio is live at: {tunnel.public_url}\n")

try:
    server.wait()
except KeyboardInterrupt:
    ngrok.disconnect(tunnel.public_url)
    server.terminate()
