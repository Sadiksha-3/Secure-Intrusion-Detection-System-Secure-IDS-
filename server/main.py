import socket
import threading
import json
import time
import os
import hashlib

from crypto.aes import decrypt
from crypto.rsa_server import load_private_key, decrypt_key
from gui.alerts import check_replay


HOST = "127.0.0.1"
PORT = 9999


SEEN_NONCES = set()
MAX_TIME_DIFF = 30  # seconds
ALERT_FILE = "alerts.json"

# ---------- Ensure alerts.json exists ----------
if not os.path.exists(ALERT_FILE):
    with open(ALERT_FILE, "w") as f:
        # f.write("[]")
        json.dump([], f)

# ---------- Load server private key ----------
PRIVATE_KEY = load_private_key("server_private.pem")



# ---------- Helper function for exact receive ----------
def recv_exact(conn, size):
    data = b""
    while len(data) < size:
        packet = conn.recv(size - len(data))
        if not packet:
            return None
        data += packet
    return data

# ---------- Thread-safe file save ----------
file_lock = threading.Lock()
def save_alert(data):
    with file_lock:
        with open(ALERT_FILE, "r+") as f:
            alerts = json.load(f)
            alerts.append(data)
            f.seek(0)
            json.dump(alerts, f, indent=2)
            f.truncate()

# def save_alert(alert):
#     with open(ALERT_FILE, "r+") as f:
#         data = json.load(f)
#         data.append(alert)
#         f.seek(0)
#         json.dump(data, f, indent=2)

# ---------- Handle client connection ----------  # Updated: Replaced entire content with the new simplified logic as per solution
def handle_client(conn, addr):
    print(f"[+] Connection from {addr}")

    try:
        # 1️⃣ Receive JSON length
        length_bytes = recv_exact(conn, 4)
        if not length_bytes:
            return

        length = int.from_bytes(length_bytes, 'big')

        # 2️⃣ Receive JSON data
        data_bytes = recv_exact(conn, length)
        if not data_bytes:
            return
        
# TEMP: skip crypto, treat received data as raw JSON bytes  # Updated: Replaced JSON decode with temporary fix as per solution
        try:
            data = json.loads(data_bytes.decode("utf-8"))
        except Exception as e:
            print("[ERROR] JSON decode failed (expected for now):", e)
            return

        print("\n[SECURE ALERT RECEIVED]")
        print(json.dumps(data, indent=2))  

# Inserted: Validation block for replay and time window protection (after JSON print, before save)
        timestamp = data.get("timestamp")
        nonce = data.get("nonce")

        # Replay protection
        if nonce in SEEN_NONCES:
            print("[!] Replay attack detected — dropped")
            return

        # Time window protection
        if abs(time.time() - timestamp) > MAX_TIME_DIFF:
            print("[!] Stale alert — dropped")
            return

        SEEN_NONCES.add(nonce)

        # # 3️⃣ Decode JSON
        # payload = json.loads(data_bytes.decode())
        nonce = data.get("nonce")

        is_replay = check_replay(nonce)

        data["replay"] = is_replay

        if is_replay(nonce):
            print("⚠️ REPLAY ATTACK DETECTED:", nonce)
        else:
            SEEN_NONCES.add(nonce) 
            return

        # print("\n[SECURE ALERT RECEIVED]")
        # print(json.dumps(payload, indent=2))

        # 4️⃣ Save alert
        save_alert(data)

        print("[+] Alert saved to alerts.json")

    except Exception as e:
        print("[ERROR] Failed to process alert:", e)

    finally:
        conn.close()

# ---------- Start threaded server ----------
def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print("[*] Secure IDS Server (threaded) listening...")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(
            target=handle_client,
            args=(conn, addr),
            daemon=True
        )
        thread.start()

if __name__ == "__main__":
    start_server()
