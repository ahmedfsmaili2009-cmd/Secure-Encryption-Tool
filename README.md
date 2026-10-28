# Secure Encryption Tool - Hybrid Cryptosystem

## Overview & Primary Purpose
Secure Encryption Tool is an advanced desktop application that implements a hybrid cryptographic architecture. It is designed to secure individual files and bulk directories using asymmetric key exchange (RSA-2048) combined with symmetric stream encryption (AES-CTR). The application automates key generation, cryptographic export (PEM), secure remote key distribution via the Telegram Bot API, and forensic data wiping.

## Core Features
- **Hybrid Cryptographic Architecture:** Generates 2048-bit RSA key pairs with OAEP padding to encapsulate and protect the symmetric AES keys used for bulk data encryption.
- **Secure Remote Key Dispatch:** Integrates the Telegram API via HTTP requests to securely dispatch private/public key pairs and passwords to remote endpoints directly from the application.
- **Forensic Data Shredding:** Enforces a multi-pass secure overwriting algorithm (`secure_wipe`) on original plaintext files post-encryption, effectively neutralizing forensic data recovery attempts.
- **Batch Processing & GUI:** Built with Tkinter, featuring a responsive UI with real-time logging, progress tracking, and recursive directory traversal for bulk encryption operations.

## Academic Certification & Technical Alignment
This project was specifically engineered to serve as the practical implementation of the competencies verified by the **IBM Python for Data Science, AI & Development** certification. It directly reflects the core modules of the curriculum:

- **Data Processing & Binary Handling:** Applying Python's advanced file I/O operations to read, manipulate, and write raw binary data streams (cryptographic chunks), demonstrating the core data processing and manipulation skills taught in the program.
- **REST API Integration:** Utilizing the `requests` library to interact with the Telegram Bot API, proving the ability to handle HTTP payloads, parse external data, and integrate web services into a Python application.
- **Modular Python Architecture:** Structuring the application using Object-Oriented Programming (OOP) principles and robust external libraries, validating the professional software development paradigms covered in the certification.

[View IBM Certificate](./Certificates/IBM_Python_Data_Science.pdf)

## Technology Stack
- **Language:** Python 3
- **Cryptography:** `cryptography` library (RSA-2048, AES-CTR, OAEP Padding, SHA-1)
- **Networking:** `requests` library (Telegram Bot API)
- **Interface:** Tkinter / TTK
- **Branding:** Custom application assets (`logo.ico`, `logo.png`)