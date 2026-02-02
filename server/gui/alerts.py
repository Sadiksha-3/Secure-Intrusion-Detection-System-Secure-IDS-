import json
import os
import sqlite3

DB_PATH = "data/alerts.db"
NONCE_FILE = "seen_nonces.json"

# ---------- Initialize Database ----------
def init_db():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL,
            nonce TEXT,
            ip TEXT,
            type TEXT,
            message TEXT,
            replay INTEGER
        )
    """)

    conn.commit()
    conn.close()

# ---------- Save Alert ----------
def save_alert(alert):
    init_db()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO alerts (timestamp, nonce, ip, type, message, replay)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        alert["timestamp"],
        alert["nonce"],
        alert["event"]["ip"],
        alert["event"]["type"],
        alert["event"]["message"],
        int(alert.get("replay", False))
    ))

    conn.commit()
    conn.close()

# ---------- Load Alerts ----------
def load_alerts():
    init_db()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        SELECT timestamp, nonce, ip, type, message, replay
        FROM alerts
        ORDER BY timestamp DESC
    """)

    rows = cur.fetchall()
    conn.close()

    alerts = []
    replay_count = 0

    for r in rows:
        alert = {
            "timestamp": r[0],
            "nonce": r[1],
            "event": {
                "ip": r[2],
                "type": r[3],
                "message": r[4]
            },
            "replay": bool(r[5])
        }
        alerts.append(alert)
        if alert["replay"]:
            replay_count += 1

    return alerts, replay_count

# ---------- Replay Protection ----------
def load_seen_nonces():
    if not os.path.exists(NONCE_FILE):
        return set()
    with open(NONCE_FILE, "r") as f:
        return set(json.load(f))

def save_seen_nonces(nonces):
    with open(NONCE_FILE, "w") as f:
        json.dump(list(nonces), f)

def check_replay(nonce):
    seen = load_seen_nonces()

    if nonce in seen:
        return True   # 🔴 replay detected

    seen.add(nonce)
    save_seen_nonces(seen)
    return False     # 🟢 fresh packet

# ---------- Replay Stats ----------
def replay_stats():
    seen = load_seen_nonces()
    return {
        "unique_packets": len(seen)
    }
