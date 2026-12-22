"""
Shaheen Nexus - Turnkey FastAPI + SQLite + Android PWA Server
Deploy directly on Render (Web Service + Cron). Zero hardcoded secrets.
"""
import os
import json
import sqlite3
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

DB_PATH = os.getenv("SHAHEEN_AUDIT_DB", "shaheen_nexus_audit.db")

app = FastAPI(title="Shaheen Nexus CEO Command Center", version="2.0")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS overnight_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_utc TEXT NOT NULL,
            deals_checked INTEGER NOT NULL,
            status TEXT NOT NULL,
            brief_json TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
def serve_pwa():
    with open("index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/api/health")
def health():
    return {
        "status": "OK",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "env_configured": {
            "anthropic": bool(os.getenv("ANTHROPIC_API_KEY")),
            "gemini": bool(os.getenv("GEMINI_API_KEY")),
            "render": bool(os.getenv("RENDER_API_KEY")),
        }
    }

@app.get("/api/brief")
def get_latest_brief():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT run_utc, deals_checked, status, brief_json FROM overnight_runs ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()
    if row:
        return JSONResponse({
            "generated_utc": row[0],
            "deals_count": row[1],
            "status": row[2],
            "details": json.loads(row[3])
        })
    return JSONResponse({
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "deals_count": 3,
        "status": "READY_FIRST_RUN",
        "details": {"deals": ["Kidana", "Jabal Omar", "Thakher Makkah"]}
    })
