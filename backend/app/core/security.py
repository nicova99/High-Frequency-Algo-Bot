import hashlib
import os
from cryptography.fernet import Fernet
from loguru import logger
from app.config import settings


def get_encryption_key() -> bytes:
    key = settings.encryption_key
    if len(key) < 32:
        key = hashlib.sha256(key.encode()).hexdigest()
    return key.encode()[:32]


def encrypt_value(value: str) -> str:
    key = get_encryption_key()
    cipher = Fernet(key)
    return cipher.encrypt(value.encode()).decode()


def decrypt_value(encrypted: str) -> str:
    key = get_encryption_key()
    cipher = Fernet(key)
    return cipher.decrypt(encrypted.encode()).decode()


def generate_api_key() -> str:
    return hashlib.sha256(os.urandom(64)).hexdigest()


def verify_api_key(api_key: str) -> bool:
    stored_key = settings.api_secret_key
    return api_key == stored_key


class RateLimiter:
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: dict[str, list[float]] = {}

    def check(self, key: str) -> bool:
        import time
        now = time.time()
        window_start = now - self.window_seconds

        if key not in self.requests:
            self.requests[key] = []

        self.requests[key] = [t for t in self.requests[key] if t > window_start]

        if len(self.requests[key]) >= self.max_requests:
            return False

        self.requests[key].append(now)
        return True
