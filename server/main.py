import socket
import threading
import json
import time
import os

# from gui.alerts import check_replay, save_alert

# ---------------- Configuration ----------------
HOST = "127.0.0.1"
PORT = 9999
MAX_TIME_DIFF = 30  # seconds
ALERT_FILE = "alerts.json"

# Keep track of seen nonces for replay protection
SEEN_NONCES = set()

# ---------------- Ensure alerts file exists ----------------
if not os.path.exists(ALERT_FILE):
    with open(ALERT_FILE, "w") as f:
        json.dump([], f)

# ---------------- Helper: Receive exact bytes ----------------
def recv_exact(conn, size):
    data = b""
    while len(data) < size:
        packet = conn.recv(size - len(data))
        if not packet:
            return None
        data += packet
    return data

# ---------------- Thread-safe JSON save ----------------
file_lock = threading.Lock()
def save_alert_threadsafe(data):
    with file_lock:
        with open(ALERT_FILE, "r+") as f:
            alerts = json.load(f)
            alerts.append(data)
            f.seek(0)
            json.dump(alerts, f, indent=2)
            f.truncate()

# ---------------- Handle client connection ----------------
def handle_client(conn, addr):
    print(f"[+] Connection from {addr}")
    try:
        
        length_bytes = recv_exact(conn, 4)
        if not length_bytes:
            return
        length = int.from_bytes(length_bytes, 'big')

       
        data_bytes = recv_exact(conn, length)
        if not data_bytes:
            return

       
        try:
            data = json.loads(data_bytes.decode("utf-8"))
        except Exception as e:
            print("[ERROR] JSON decode failed:", e)
            return

        print("\n[SECURE ALERT RECEIVED]")
        print(json.dumps(data, indent=2))

        # ---------------- Replay and Time Protection ----------------
        timestamp = data.get("timestamp")
        nonce = data.get("nonce")

        if nonce in SEEN_NONCES:
            print("[!] Replay attack detected — dropped")
            data["replay"] = True
        else:
            SEEN_NONCES.add(nonce)
            data["replay"] = check_replay(nonce)

        if abs(time.time() - timestamp) > MAX_TIME_DIFF:
            print("[!] Stale alert — dropped")
            return

        if data["replay"]:
            print("⚠️ REPLAY ATTACK DETECTED:", nonce)

        # ---------------- Save alert ----------------
        save_alert_threadsafe(data)
        save_alert(data)  # optional if using SQLite
        print("[+] Alert saved successfully")

    except Exception as e:
        print("[ERROR] Failed to process alert:", e)

    finally:
        conn.close()

# ---------------- Start server ----------------
def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[*] Secure IDS Server listening on {HOST}:{PORT} (threaded)")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(
            target=handle_client,
            args=(conn, addr),
            daemon=True
        )
        thread.start()

# ---------------- Run server ----------------
if __name__ == "__main__":
    start_server()
