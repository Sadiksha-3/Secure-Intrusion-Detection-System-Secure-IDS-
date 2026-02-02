from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization, hashes

# global public key (loaded ONCE)
_PUBLIC_KEY = None

def load_public_key(path):
    global _PUBLIC_KEY
    with open(path, "rb") as f:
        _PUBLIC_KEY = serialization.load_pem_public_key(f.read())
    return _PUBLIC_KEY

def encrypt_key(aes_key: bytes):
    if _PUBLIC_KEY is None:
        raise RuntimeError("Public key not loaded before encrypt_key()")

    return _PUBLIC_KEY.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
