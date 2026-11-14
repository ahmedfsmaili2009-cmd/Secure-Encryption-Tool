# Secure-Encryption-Tool

Hybrid RSA-2048 (OAEP) and AES-CTR file and folder encryption utility featuring PEM key management, optional Telegram Bot API key dispatch, and plaintext cleanup.

**Portfolio & Live Showcase:** [ahmed-smail.me](https://ahmed-smail.me)

---

## Overview

`Secure-Encryption-Tool` implements a two-tier hybrid cryptosystem inside a straightforward desktop GUI so non-technical users can protect individual files or nested directories without command-line workflows. Each payload is encrypted with a fresh symmetric key encapsulated under a 2048-bit RSA public key.

---

## Key Features

- **Hybrid RSA + AES Architecture:** Generates 2048-bit RSA key pairs (`rsa`), protects per-payload AES secrets using `OAEP` padding, and encrypts bulk data via `AES-CTR`.
- **File & Folder Batch Processing:** Encrypts or decrypts single files or traverses entire directory trees recursively from a dual-pane Tkinter GUI.
- **PEM Key Import / Export:** Generates or imports `.pem` public and private key files directly inside the interface.
- **Optional Remote Key Dispatch:** Sends generated credentials or keys over HTTPS to a user-configured Telegram chat via `requests`.
- **Plaintext Overwrite Cleanup:** Applies `secure_wipe` with `os.urandom` passes after encryption completes.

---

## Security & Cryptographic Architecture

1. **Asymmetric Envelope:** RSA-2048 key generation and `OAEP` padding (`cryptography.hazmat.primitives.asymmetric`).
2. **Bulk Cipher:** Symmetric `AES` in `CTR` mode (`cryptography.hazmat.primitives.ciphers`) for streaming file chunks without block-padding expansion.
3. **Credential Hygiene:** Generated symmetric material is cleaned from temporary files/buffers after wrapping, and source plaintext files undergo multi-pass overwrite before removal.

---

## Repository Structure

| File | Description |
| :--- | :--- |
| `Secure Encryption Tool.py` | Main Tkinter GUI, RSA/AES hybrid engine, PEM manager, and Telegram dispatcher |
| `requirements.txt` | Python dependencies (`cryptography>=41.0.0`, `requests>=2.31.0`) |
| `logo.png` / `logo.ico` | Application brand icon assets |
| `Certificates/IBM_Python_Data_Science.pdf` | Verified IBM Python for Data Science, AI & Development Certificate |

---

## Usage

```bash
git clone https://github.com/ahmedfsmaili2009-cmd/Secure-Encryption-Tool.git
cd Secure-Encryption-Tool
pip install -r requirements.txt
python "Secure Encryption Tool.py"
```

---

## Academic Verification

- **IBM Python for Data Science, AI & Development:** [View Official Certificate](./Certificates/IBM_Python_Data_Science.pdf)
- **Full Portfolio Context:** [https://ahmed-smail.me](https://ahmed-smail.me)
