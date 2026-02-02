import os
from agent.crypto.aes import generate_aes_key, encrypt
from server.crypto.aes import decrypt

# test message
data = b"HELLO IDS SYSTEM"

# generate key
key = generate_aes_key()

# encrypt (agent side)
encrypted = encrypt(data, key)

# decrypt (server side)
decrypted = decrypt(encrypted, key)

print("AES OK:", decrypted == data)
