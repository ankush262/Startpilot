"""Vercel Python serverless entrypoint for the StartPilot FastAPI backend.

Routes /api/* and /health here via vercel.json rewrites.
SQLite agent-run history goes to /tmp (ephemeral on Vercel).
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("AGENT_RUNS_DB_PATH", "/tmp/agent_runs.sqlite3")
os.environ.setdefault(
    "FRONTEND_URL",
    "https://startpilotapp.vercel.app,https://startpilot-ai.vercel.app,"
    "https://startpilot-in.vercel.app,https://getstartpilot.vercel.app,"
    "http://localhost:5173",
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.main import app  # noqa: E402,F401  (Vercel detects this ASGI app)
