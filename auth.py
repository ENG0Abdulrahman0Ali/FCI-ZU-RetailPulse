"""Simple local authentication for a classroom app.

Credentials live in config/users.json (gitignored). Passwords are stored as
PBKDF2-HMAC hashes, not plaintext. The app should only run on a trusted PC.
"""
import hashlib
import hmac
import json
import secrets
from pathlib import Path

USERS_PATH = Path(__file__).resolve().parent / "config" / "users.json"
ROLES = ("admin", "analyst", "viewer")
ITERATIONS = 310_000


def make_password_record(password):
    if len(password) < 10:
        raise ValueError("Password must be at least 10 characters.")
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return {"salt": salt.hex(), "hash": digest.hex(), "iterations": ITERATIONS}


def verify_password(password, record):
    try:
        salt = bytes.fromhex(record["salt"])
        expected = bytes.fromhex(record["hash"])
        iterations = int(record["iterations"])
        if not (100_000 <= iterations <= 1_000_000):
            return False
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, iterations
        )
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError, KeyError):
        return False


def load_users():
    try:
        with USERS_PATH.open("r", encoding="utf-8") as file:
            users = json.load(file)
    except (OSError, ValueError):
        return {}
    return users if isinstance(users, dict) else {}


def authenticate(username, password):
    user = load_users().get(username.strip())
    if not isinstance(user, dict) or user.get("role") not in ROLES:
        return None
    if verify_password(password, user):
        return {"username": username.strip(), "role": user["role"]}
    return None


def allowed_pages(role):
    if role not in ROLES:
        return []
    base = ["Dashboard"]
    if role in ("admin", "analyst"):
        base += ["Data Workflow", "Visualizations", "Statistics & Probability"]
    if role == "admin":
        base += ["Sales Management"]
    return base
