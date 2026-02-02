import os, sys
sys.path.append(os.getcwd())

from agent.crypto.rsa_client import encrypt_key, load_public_key
from server.crypto.rsa_server import decrypt_key, load_private_key

aes_key = os.urandom(32)

pub = load_public_key("agent/crypto/server_public.pem")
priv = load_private_key("server/crypto/server_private.pem")

enc = encrypt_key(aes_key, pub)

print("TYPE OF priv:", type(priv))
print("TYPE OF enc:", type(enc))

dec = decrypt_key(enc, priv)
print("RSA OK:", aes_key == dec)
