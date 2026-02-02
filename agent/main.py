import threading
import time
import json
from queue import Queue
import socket
import uuid
import hashlib

from log_monitor.reader import follow_log
from log_monitor.parser import parse_log
from detection.brute_force import BruteForceDetector
from crypto.aes import encrypt, generate_aes_key
from crypto.rsa_client import load_public_key, encrypt_key

# ---------------- CONFIG ----------------
LOG_FILE = "sample_logs/auth.log"
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 9999
PUBLIC_KEY_PATH = "crypto/server_public.pem"

# Queue for alerts
alert_queue = Queue()

# Detector
detector = BruteForceDetector()

# Load server public key for AES encryption
SERVER_PUBLIC_KEY = load_public_key(PUBLIC_KEY_PATH)

# ---------------- THREAD: Log Reader ----------------
def log_reader():
    print("[*] Log reader thread started...")
    for line in follow_log(LOG_FILE):
        event = parse_log(line)
        if event:
            ip = event["ip"]
            if detector.check(ip):
                alert_msg = {
                    "timestamp": int(time.time()),
                    "ip": ip,
                    "type": "brute_force",
                    "message": f"Brute force attack detected from {ip}"
                }
                alert_queue.put(alert_msg)
                print(f"🚨 Alert queued: {ip}")
            else:
                print("[FAILED LOGIN]", ip)

# ---------------- THREAD: Alert Sender ----------------
def alert_sender():
    print("[*] Alert sender thread started...")

    while True:
        alert = alert_queue.get()   # ✅ THIS LINE CREATES "alert"

        if alert is None:
            break

        # Build payload
        payload = {
            "timestamp": int(time.time()),
            "nonce": str(uuid.uuid4()),
            "event": alert
        }

        json_bytes = json.dumps(payload).encode("utf-8")

        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((SERVER_HOST, SERVER_PORT))
                s.sendall(len(json_bytes).to_bytes(4, "big"))
                s.sendall(json_bytes)

            print(f"[SENT] Alert for {alert['ip']}")

        except Exception as e:
            print("[ERROR] Sending alert:", e)



# ---------------- MAIN ----------------
def main():
    print("[*] IDS Agent started (threaded mode)...")

    # Start threads
    reader_thread = threading.Thread(target=log_reader, daemon=True)
    sender_thread = threading.Thread(target=alert_sender, daemon=True)
    reader_thread.start()
    sender_thread.start()

    # Keep main alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[*] Shutting down...")
        alert_queue.put(None)  # stop sender thread
        reader_thread.join()
        sender_thread.join()

if __name__ == "__main__":
    main()
