
# CryptoCanvas 🎨🔒

**Encrypt your secrets directly into viewable art.**

CryptoCanvas is a web application that combines robust cryptography with steganography. It allows you to take a secret message, encrypt it with a strong password, and then embed that encrypted data invisibly into the blue channel of a "cover" image.

The resulting artwork looks normal at a glance but secretly functions as a "lockbox." Only someone with the original password can extract and decrypt the hidden message.

## 🚀 Features

  * **Robust Encryption:** Uses **AES-GCM 256** for authenticated encryption. This not only keeps your data secret but also prevents it from being tampered with.
  * **Secure Key Derivation:** Implements **PBKDF2** with a random salt to derive a strong encryption key from your password, protecting against brute-force and rainbow table attacks.
  * **Creative Steganography:** Encrypted data is converted into a QR code and embedded into the **blue channel** of a cover image. The red and green channels are left untouched.
  * **Distortion-Free Embedding:** Uses a "Square-in-Rectangle" algorithm. The square QR code is centered and scaled to the cover image's smallest dimension, ensuring neither the QR code nor the original art is stretched or distorted.
  * **Simple Web Interface:** A clean, two-column Dash application for an easy-to-use encryption and decryption workflow.

## ⚙️ How It Works

The entire process is built on a clean, separated architecture.

### Encryption Flow

1.  **Input:** You provide a cover image, a secret message, and a password.
2.  **Encrypt (in `core/crypto.py`):**
      * A random salt is generated.
      * PBKDF2 derives a 32-byte key from your password and the salt.
      * AES-GCM encrypts your message, producing a `ciphertext`, `nonce`, and `tag`.
      * The `salt`, `nonce`, and `ciphertext` are bundled into a JSON string.
3.  **Embed (in `core/stegan_art.py`):**
      * A QR code is generated from the encrypted JSON bundle.
      * This square QR code is resized to fit the smallest dimension of your cover art (e.g., a 1920x1080 image gets a 1080x1080 QR).
      * A new, black blue-channel canvas is created at the original art's size (1920x1080).
      * The 1080x1080 QR code is pasted into the center of this black canvas.
4.  **Merge:** The original Red and Green channels are merged with the new, custom Blue channel.
5.  **Output:** You get a new "CryptoCanvas" image that looks nearly identical to the original but now contains your hidden, encrypted data.

### Decryption Flow

1.  **Input:** You upload the CryptoCanvas image.
2.  **Extract (in `core/stegan_art.py`):** The application splits the image channels and displays only the Blue channel, revealing the centered QR code.
3.  **Transfer:** You can download the QR code to scan with a phone or (more easily) copy the "Encrypted Data Bundle" text from the encryption step.
4.  **Decrypt (in `core/crypto.py`):**
      * You paste the encrypted JSON bundle and enter the password.
      * The app parses the JSON to get the `salt`, `nonce`, and `ciphertext`.
      * It re-derives the *exact same* key using your password and the retrieved `salt`.
      * It attempts to decrypt the data with AES-GCM.
5.  **Output:**
      * **Success:** If the password is correct, the data is authenticated and decrypted, revealing your secret message.
      * **Failure:** If the password is wrong (or the data is corrupt), AES-GCM raises an `InvalidTag` error, and the app reports "Decryption Failed."

## Project Structure

```
/CryptoCanvas/
├── app.py              # The main Dash web application (UI and callbacks)
├── requirements.txt    # All Python dependencies
│
├── core/
│   ├── __init__.py
│   ├── crypto.py       # The "Vault": Handles all encryption/decryption
│   └── stegan_art.py   # The "Art Studio": Handles all PIL image manipulation
│
└── assets/
    └── style.css       # Simple CSS for styling the app
```

## 🛠️ Setup & Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/CryptoCanvas.git
    cd CryptoCanvas
    ```

2.  **Create and activate a virtual environment:**

    ```bash
    # Windows
    python -m venv venv
    .\venv\Scripts\activate

    # macOS / Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the application:**

    ```bash
    python app.py
    ```

    The app will be running at `http://127.0.0.1:8050/`.

## 💻 Technology Stack

  * **Backend & Web:** Dash
  * **Cryptography:** `cryptography` (for AES-GCM and PBKDF2)
  * **Image Processing:** `Pillow` (PIL)
  * **QR Generation:** `qrcode`
  * **Data Handling:** `pybase64` (for passing data to/from Dash)
