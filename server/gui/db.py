import sqlite3
import os

DB_PATH = "data/alerts.db"

def init_db():
    os.makedirs("data", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp INTEGER,
            nonce TEXT,
            ip TEXT,
            type TEXT,
            message TEXT,
            replay INTEGER
        )
    """)

    conn.commit()
    conn.close()
