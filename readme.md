```markdown
# File Encryptor / Decryptor (AES‑GCM, password‑based)

A simple desktop application (GUI) for encrypting and decrypting files using a password.  
Built with:

- [Python](https://www.python.org/)
- [cryptography](https://cryptography.io/en/latest/) (AES‑GCM, PBKDF2)
- [Dear PyGui](https://github.com/hoffstadt/DearPyGui) for the user interface

The application uses modern, authenticated encryption (AES‑GCM) and derives encryption keys from a user‑supplied password using PBKDF2 with SHA‑256.

---

## Features

- Encrypt any file using a password
- Decrypt previously encrypted files with the same password
- Simple, user‑friendly GUI (no command line needed)
- Authenticated encryption (AES‑GCM) to detect tampering
- Secure key derivation from password using PBKDF2 (configurable iterations)
- Stores the original filename inside the encrypted file, so on decryption you get back the **original name and extension**

---

## How It Works (High‑Level)

1. **Encryption**
   - You select a file and enter a password.
   - A random salt (16 bytes) and nonce (12 bytes) are generated.
   - A 256‑bit key is derived from the password and salt using PBKDF2‑HMAC‑SHA256.
   - The file contents are encrypted using AES‑GCM.
   - The app stores:
     - `salt`  
     - `nonce`  
     - original filename (length + UTF‑8 bytes)  
     - encrypted data  
   - The output file is saved as `<original_path_without_ext>.enc`.

2. **Decryption**
   - You select a `.enc` file and enter the password.
   - The app reads:
     - `salt`  
     - `nonce`  
     - original filename (length + UTF‑8 bytes)  
     - encrypted data  
   - It derives the same key from password + salt.
   - Decrypts with AES‑GCM (fails if password is wrong or data is corrupted).
   - Saves the decrypted file using the **original filename and extension** in the same folder as the `.enc` file.

---

## File Format

The encrypted `.enc` file has the following binary layout:

```text
[salt (16 bytes)]
[nonce (12 bytes)]
[filename_length (2 bytes, big‑endian)]
[filename (filename_length bytes, UTF‑8)]
[ciphertext_with_tag (remaining bytes, AES‑GCM output)]
```

This format allows the original filename (including extension) to be fully restored during decryption.

---

## Project Structure

```text
.
├── main_gui.py       # GUI application (Dear PyGui)
├── crypto_engine.py  # CryptoManager: encryption/decryption logic
└── README.md
```

### `crypto_engine.py`

Contains the `CryptoManager` class:

- `encrypt_file(file_path: str, password: str) -> (bool, str)`
  - Encrypts the file.
  - Returns `(True, output_path)` on success, or `(False, error_message)` on failure.

- `decrypt_file(file_path: str, password: str) -> (bool, str)`
  - Decrypts the file.
  - Returns `(True, output_path)` on success, or `(False, error_message)` on failure.

Internally uses:

- `AESGCM` from `cryptography.hazmat.primitives.ciphers.aead`
- `PBKDF2HMAC` with SHA‑256 for key derivation

### `main_gui.py`

Creates the GUI and wires it to `CryptoManager`:

- File selection using Dear PyGui `file_dialog`
- Password input (hidden characters)
- “ENCRYPT FILE” and “DECRYPT FILE” buttons
- Status area for success/error messages

---

## Security Notes

- AES‑GCM provides both **confidentiality** and **integrity** (authenticated encryption).
- Keys are derived using **PBKDF2‑HMAC‑SHA256** with 100,000 iterations (configurable via `self.iterations` in `CryptoManager`).
- A random salt is generated for each file; do **not** reuse salts with the same password.
- A random nonce is generated for each encryption as required by AES‑GCM.
- The security of the system depends heavily on the **strength of the password** chosen by the user.

This project is intended as a learning / personal tool, not as a formally audited security product. Do not use it to protect data that requires certified or enterprise‑grade security without a professional review.

---

## Configuration

You can adjust a few parameters in `CryptoManager.__init__`:

```python
self.SALT_SIZE = 16      # bytes
self.NONCE_SIZE = 12     # bytes
self.iterations = 100000 # PBKDF2 iterations
```

Increasing `iterations` makes brute‑forcing passwords harder but also makes encryption/decryption slower.

---

## License

Specify your license here (e.g. MIT, Apache‑2.0, GPL‑3.0). Example:

```text
MIT License

Copyright (c) 2024 ...
```

---

## Disclaimer

Use at your own risk. The author is not responsible for any data loss, leaks, or other issues caused by misuse of this software.
```