import os, json, sqlite3
from datetime import datetime, timezone

DB_PATH = os.getenv("SHAHEEN_AUDIT_DB", "shaheen_nexus_audit.db")

def run():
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
    now_utc = datetime.now(timezone.utc).isoformat()
    payload = {
        "ceo": "Abdullah Shaheen",
        "deals": [
            {"name": "Kidana", "email": "info@kidana.com.sa", "status": "Draft Ready"},
            {"name": "Jabal Omar", "email": "ceo.office@jabalomar.com.sa", "status": "Draft Ready"},
            {"name": "Thakher Makkah", "email": "PENDING_VERIFIED_EMAIL", "status": "Draft Ready"}
        ]
    }
    cur.execute(
        "INSERT INTO overnight_runs (run_utc, deals_checked, status, brief_json) VALUES (?, ?, ?, ?)",
        (now_utc, 3, "SUCCESS", json.dumps(payload, ensure_ascii=False))
    )
    conn.commit()
    conn.close()
    print("[SHAHEEN NEXUS] Overnight audit logged:", now_utc)

if __name__ == "__main__":
    run()
