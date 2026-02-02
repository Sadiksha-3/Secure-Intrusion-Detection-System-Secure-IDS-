import os, sys
sys.path.append(os.getcwd())

from agent.crypto.aes import generate_aes_key, encrypt
from server.crypto.aes import decrypt
from agent.crypto.rsa_client import encrypt_key, load_public_key
from server.crypto.rsa_server import decrypt_key, load_private_key

# load RSA keys
SERVER_PUBLIC_KEY = load_public_key("agent/crypto/server_public.pem")
SERVER_PRIVATE_KEY = load_private_key("server/crypto/server_private.pem")

data = b"HYBRID CRYPTO TEST"

# ---------- agent side ----------
aes_key = generate_aes_key()
encrypted_data = encrypt(data, aes_key)
encrypted_key = encrypt_key(aes_key, SERVER_PUBLIC_KEY)

# ---------- server side ----------
decrypted_key = decrypt_key(encrypted_key, SERVER_PRIVATE_KEY)
decrypted_data = decrypt(encrypted_data, decrypted_key)

print("HYBRID OK:", decrypted_data == data)
