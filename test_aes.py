import os
from agent.crypto.aes import generate_aes_key, encrypt
from server.crypto.aes import decrypt

data = b"HELLO IDS SYSTEM"

key = generate_aes_key()

encrypted = encrypt(data, key)

decrypted = decrypt(encrypted, key)

print("AES OK:", decrypted == data)
