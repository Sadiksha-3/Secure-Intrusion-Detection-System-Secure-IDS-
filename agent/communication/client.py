import socket
import time
import json
import uuid

from crypto.aes import encrypt
from crypto.rsa_client import generate_aes_key, encrypt_aes_key

SERVER = ("127.0.0.1", 9000)

def send_alert(message: str):
    aes_key = generate_aes_key()
    encrypted_key = encrypt_aes_key(aes_key, "../server/keys/public.pem")

    payload = {
        "timestamp": int(time.time()),
        "nonce": str(uuid.uuid4()),
        "message": message
    }

    print("[DEBUG] JSON payload before encryption:", payload)
    
    encrypted_payload = encrypt(
        json.dumps(payload).encode(),
        aes_key
    )

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(SERVER)

    sock.sendall(encrypted_key)
    sock.sendall(encrypted_payload)

    sock.close()
