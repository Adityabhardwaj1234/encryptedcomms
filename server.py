from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime
import json, os, threading, base64, hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from key_decryptor import decrypt_key  # Your AES key decryption script

# Flask setup
app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

# File paths
LOG_FILE = "Logs.jsonl"
CONFIG_FILE = "config.json"
file_lock = threading.Lock()

# --- Load Config ---
if not os.path.exists(CONFIG_FILE):
    raise FileNotFoundError("Config file missing. Please create config.json with encrypted keys.")

with open(CONFIG_FILE, "r") as f:
    cfg = json.load(f)

API_KEY_HASH = cfg["api_key"]  # This should be SHA256 hashed
AES_KEY = decrypt_key(cfg["encrypted_aes_key"])  # Decrypted AES key (bytes)

# --- AES Helper Functions ---
def encrypt_data(data_bytes):
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CFB(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    return base64.b64encode(iv + encryptor.update(data_bytes) + encryptor.finalize()).decode()

def decrypt_data(data_b64):
    raw = base64.b64decode(data_b64)
    iv, ciphertext = raw[:16], raw[16:]
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CFB(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    return decryptor.update(ciphertext) + decryptor.finalize()

# --- API Key Middleware ---
def require_api_key(func):
    def wrapper(*args, **kwargs):
        client_key = request.headers.get("X-API-KEY")
        if not client_key or hashlib.sha256(client_key.encode()).hexdigest() != API_KEY_HASH:
            return jsonify({"status": "error", "message": "Unauthorized"}), 401
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

# --- JSONL File Handling ---
def append_log(entry_dict):
    with file_lock, open(LOG_FILE, "a", encoding="utf-8") as f:
        encrypted_line = encrypt_data(json.dumps(entry_dict).encode("utf-8"))
        f.write(encrypted_line + "\n")

def read_all_logs(start_line=0):
    if not os.path.exists(LOG_FILE):
        return []
    with file_lock, open(LOG_FILE, "r", encoding="utf-8") as f:
        logs = []
        for idx, line in enumerate(f):
            if idx < start_line:
                continue
            try:
                decrypted = decrypt_data(line.strip()).decode("utf-8")
                logs.append(json.loads(decrypted))
            except Exception:
                continue
        return logs

# --- Routes ---
@app.route("/", methods=["POST"])
@require_api_key
def log_data():
    try:
        data = request.get_json(force=True)
        entry = {
            "ip": request.remote_addr,
            "time": datetime.now().isoformat(),
            "data": data
        }
        append_log(entry)
        return jsonify({"status": "success", "message": "Logged"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/data", methods=["GET"])
@require_api_key
def get_logs():
    start_line = int(request.args.get("start", 0))  # Start from line N
    logs = read_all_logs(start_line)
    return jsonify({"received": logs}), 200

@app.route("/reset", methods=["POST"])
@require_api_key
def reset_logs():
    with file_lock, open(LOG_FILE, "w") as f:
        pass
    return jsonify({"status": "success", "message": "Logs cleared"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)
