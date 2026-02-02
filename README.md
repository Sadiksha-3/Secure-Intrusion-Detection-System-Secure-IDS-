# 🛡 Secure Intrusion Detection System (Secure IDS)

A secure, Python-based Intrusion Detection System that detects brute-force login attempts, securely transmits alerts using hybrid cryptography, prevents replay attacks, stores alerts in a database, and visualizes them through a live dashboard.

---

## 🚀 Features

- 🔍 Real-time log monitoring
- 🚨 Brute-force attack detection
- 🔐 Hybrid encryption (AES + RSA)
- 🛡 Replay attack protection using nonce
- 💾 Secure alert storage using SQLite
- 🖥 Live dark-theme web dashboard (Flask)
- 🔴 Replay alerts highlighted visually

---

## 🏗 System Architecture

Log File
   ↓
Brute Force Detector
   ↓
JSON Alert
   ↓
AES Encryption
   ↓
RSA Encrypted AES Key
   ↓
Secure Socket Transfer
   ↓
Server Decryption
   ↓
Replay Detection
   ↓
SQLite Storage
   ↓
Flask Dashboard

## 🏗 System structure 

secure IDS system/
├─ agent/
│   ├─ main.py
│   ├─ crypto/
│   │   ├─ aes.py
│   │   ├─ rsa_client.py
│   ├─ detection/
│   └─ log_monitor/
│
├─ server/
│   ├─ main.py
│   ├─ gui/
│   │   ├─ dashboard.py
│   │   ├─ alerts.py
│   ├─ templates/
│   │   └─ index.html
│   ├─ data/
│   │   └─ alerts.db
│   └─ crypto/
│       ├─ rsa_server.py
│       └─ server_private.pem
│
└─ README.md 
