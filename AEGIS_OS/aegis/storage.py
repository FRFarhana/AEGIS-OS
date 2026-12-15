"""Small SQLite persistence layer for AEGIS telemetry and incidents."""
import json, sqlite3
from pathlib import Path
from threading import RLock

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "aegis.db"
_lock = RLock()

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    return con

def initialize():
    with _lock, connect() as con:
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("CREATE TABLE IF NOT EXISTS metrics (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, payload TEXT NOT NULL)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_metrics_time ON metrics(timestamp)")
        con.execute("CREATE TABLE IF NOT EXISTS incidents (id TEXT PRIMARY KEY, timestamp TEXT NOT NULL, severity TEXT NOT NULL, payload TEXT NOT NULL)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_incidents_time ON incidents(timestamp)")
        con.execute("CREATE TABLE IF NOT EXISTS integrity_baseline (path TEXT PRIMARY KEY, sha256 TEXT NOT NULL, size INTEGER NOT NULL, modified REAL NOT NULL)")

def save_snapshot(row):
    with _lock, connect() as con:
        con.execute("INSERT INTO metrics(timestamp,payload) VALUES(?,?)", (row.get("timestamp", ""), json.dumps(row)))
        con.execute("DELETE FROM metrics WHERE id NOT IN (SELECT id FROM metrics ORDER BY id DESC LIMIT 5000)")

def save_incidents(items):
    if not items: return
    with _lock, connect() as con:
        con.executemany("INSERT OR IGNORE INTO incidents(id,timestamp,severity,payload) VALUES(?,?,?,?)", [(x["id"], x["timestamp"], x["severity"], json.dumps(x)) for x in items])
        con.execute("DELETE FROM incidents WHERE rowid NOT IN (SELECT rowid FROM incidents ORDER BY timestamp DESC LIMIT 500)")

def recent_metrics(limit=240):
    with _lock, connect() as con:
        rows = con.execute("SELECT payload FROM metrics ORDER BY id DESC LIMIT ?", (int(limit),)).fetchall()
    return [json.loads(x[0]) for x in reversed(rows)]

def recent_incidents(limit=100):
    with _lock, connect() as con:
        rows = con.execute("SELECT payload FROM incidents ORDER BY timestamp DESC LIMIT ?", (int(limit),)).fetchall()
    return [json.loads(x[0]) for x in rows]

def diagnostics():
    with _lock, connect() as con:
        metric_count = con.execute("SELECT COUNT(*) FROM metrics").fetchone()[0]
        incident_count = con.execute("SELECT COUNT(*) FROM incidents").fetchone()[0]
    return {"database": str(DB_PATH), "database_status": "online", "stored_samples": metric_count,
            "stored_incidents": incident_count, "retention": "up to 5,000 metric samples and 500 incidents"}


def save_integrity_baseline(rows):
    with _lock, connect() as con:
        con.executemany("INSERT OR REPLACE INTO integrity_baseline(path,sha256,size,modified) VALUES(?,?,?,?)", rows)

def get_integrity_baseline():
    with _lock, connect() as con:
        return [dict(x) for x in con.execute("SELECT path,sha256,size,modified FROM integrity_baseline ORDER BY path").fetchall()]
