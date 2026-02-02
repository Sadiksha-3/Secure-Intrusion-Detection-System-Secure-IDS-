# # # server/crypto/aes.py
# from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
# from cryptography.hazmat.primitives import padding as sym_padding
# from cryptography.hazmat.backends import default_backend
# import os

# def encrypt(plaintext: bytes, key: bytes):
#     iv = os.urandom(16)
#     padder = sym_padding.PKCS7(128).padder()
#     padded_data = padder.update(plaintext) + padder.finalize()
#     cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
#     encryptor = cipher.encryptor()
#     ciphertext = encryptor.update(padded_data) + encryptor.finalize()
#     return iv + ciphertext

# def decrypt(ciphertext: bytes, key: bytes):
#     iv = ciphertext[:16]
#     actual_cipher = ciphertext[16:]
#     cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
#     decryptor = cipher.decryptor()
#     padded_plaintext = decryptor.update(actual_cipher) + decryptor.finalize()
#     unpadder = sym_padding.PKCS7(128).unpadder()
#     plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()
#     return plaintext
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

def decrypt(data, key):
    iv = data[:16]
    ciphertext = data[16:]

    cipher = Cipher(
        algorithms.AES(key),
        modes.CBC(iv),
        backend=default_backend()
    )
    decryptor = cipher.decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()

    unpadder = padding.PKCS7(128).unpadder()
    return unpadder.update(padded) + unpadder.finalize()
