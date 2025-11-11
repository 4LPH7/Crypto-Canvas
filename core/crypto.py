import os
import json
import base64
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.backends import default_backend

# --- Cryptographic Constants ---
# Using PBKDF2 for key derivation. 100,000 is a safe minimum.
PBKDF2_ITERATIONS = 100_000
KEY_SIZE_BYTES = 32  # 32 bytes = 256 bits (for AES-256)
SALT_SIZE_BYTES = 16 # 16 bytes = 128 bits
NONCE_SIZE_BYTES = 12 # 12 bytes = 96 bits (GCM standard)

backend = default_backend()

def encrypt(plaintext: str, password: str) -> str:
    """
    Encrypts plaintext using AES-GCM with a key derived from the password.
    Returns a JSON string containing all data needed for decryption.
    """
    try:
        # 1. Generate a secure random salt
        salt = os.urandom(SALT_SIZE_BYTES)
        
        # 2. Derive a cryptographic key from the password and salt
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=KEY_SIZE_BYTES,
            salt=salt,
            iterations=PBKDF2_ITERATIONS,
            backend=backend
        )
        key = kdf.derive(password.encode('utf-8'))
        
        # 3. Encrypt using AES-GCM (an Authenticated Encryption mode)
        aesgcm = AESGCM(key)
        nonce = os.urandom(NONCE_SIZE_BYTES) # GCM needs a unique nonce
        
        plaintext_bytes = plaintext.encode('utf-8')
        
        # Encrypt and get the ciphertext and authentication tag
        ciphertext = aesgcm.encrypt(nonce, plaintext_bytes, None)
        
        # 4. Bundle all data needed for decryption.
        # We must Base64 encode the binary data for JSON serialization.
        bundle = {
            'salt': base64.b64encode(salt).decode('utf-8'),
            'nonce': base64.b64encode(nonce).decode('utf-8'),
            'ciphertext': base64.b64encode(ciphertext).decode('utf-8')
        }
        
        # Return as a JSON string
        return json.dumps(bundle)
        
    except Exception as e:
        print(f"Encryption error: {e}")
        raise

def decrypt(bundle_json: str, password: str) -> str | None:
    """
    Decrypts a JSON bundle from the encrypt function using the password.
    Returns the original plaintext string, or None if decryption fails
    (e.g., wrong password, tampered data).
    """
    try:
        # 1. Parse the JSON bundle and decode from Base64
        bundle = json.loads(bundle_json)
        salt = base64.b64decode(bundle['salt'])
        nonce = base64.b64decode(bundle['nonce'])
        ciphertext = base64.b64decode(bundle['ciphertext'])
        
        # 2. Re-derive the *exact same key* using the provided salt
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=KEY_SIZE_BYTES,
            salt=salt,
            iterations=PBKDF2_ITERATIONS,
            backend=backend
        )
        key = kdf.derive(password.encode('utf-8'))
        
        # 3. Decrypt using AES-GCM
        aesgcm = AESGCM(key)
        
        # This step will fail if the password is wrong (wrong key)
        # or if the data was tampered with, raising an InvalidTag exception.
        # This is the "Authenticated" part of AEAD.
        decrypted_bytes = aesgcm.decrypt(nonce, ciphertext, None)
        
        # 4. Decode from bytes back to a string
        return decrypted_bytes.decode('utf-8')
        
    except InvalidTag:
        # This is the expected failure for a wrong password.
        print("Decryption failed: Invalid password or corrupt data (InvalidTag).")
        return None
    except (KeyError, json.JSONDecodeError, base64.binascii.Error) as e:
        # Handle malformed data
        print(f"Decryption failed: Malformed bundle. {e}")
        return None
    except Exception as e:
        print(f"An unexpected decryption error occurred: {e}")
        return None