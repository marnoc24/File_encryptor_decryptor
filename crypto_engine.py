import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class CryptoManager:
    def __init__(self):
        self.SALT_SIZE = 16
        self.NONCE_SIZE = 12
        self.iterations = 100000

    def _derive_key(self, password: str, salt: bytes) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=self.iterations,
        )
        return kdf.derive(password.encode("utf-8"))

    def encrypt_file(self, file_path: str, password: str):
        try:
            with open(file_path, "rb") as f:
                data = f.read()

            salt = os.urandom(self.SALT_SIZE)
            nonce = os.urandom(self.NONCE_SIZE)

            key = self._derive_key(password, salt)
            aesgcm = AESGCM(key)
            encrypted_data = aesgcm.encrypt(nonce, data, None)

            original_name = os.path.basename(file_path)         
            original_name_bytes = original_name.encode("utf-8")
            name_len = len(original_name_bytes)

            if name_len > 65535:
                return False, "File name too long to store in header."

            name_len_bytes = name_len.to_bytes(2, byteorder="big")

            filename_without_ext = os.path.splitext(file_path)[0]
            output_path = filename_without_ext + ".enc"

            with open(output_path, "wb") as f:
                # [salt][nonce][name_len(2B)][name_bytes][encrypted_data]
                f.write(salt)
                f.write(nonce)
                f.write(name_len_bytes)
                f.write(original_name_bytes)
                f.write(encrypted_data)

            print(f"File encrypted successfully: {output_path}")
            return True, output_path

        except Exception as e:
            print(f"Encryption failed: {e}")
            return False, str(e)

    def decrypt_file(self, file_path: str, password: str):
        try:
            with open(file_path, "rb") as f:
                salt = f.read(self.SALT_SIZE)
                nonce = f.read(self.NONCE_SIZE)

                name_len_bytes = f.read(2)
                if len(name_len_bytes) != 2:
                    raise ValueError("Invalid encrypted file format (no name length).")

                name_len = int.from_bytes(name_len_bytes, byteorder="big")

                original_name_bytes = f.read(name_len)
                if len(original_name_bytes) != name_len:
                    raise ValueError("Invalid encrypted file format (name truncated).")

                original_name = original_name_bytes.decode("utf-8")

                encrypted_data = f.read()

            key = self._derive_key(password, salt)
            aesgcm = AESGCM(key)
            decrypted_data = aesgcm.decrypt(nonce, encrypted_data, None)

            directory = os.path.dirname(file_path)
            output_path = os.path.join(directory, original_name)

            with open(output_path, "wb") as f:
                f.write(decrypted_data)

            print(f"Success! File was decrypted: {output_path}")
            return True, output_path

        except Exception as e:
            print(f"Decryption error (wrong password or invalid file?): {e}")
            return False, str(e)