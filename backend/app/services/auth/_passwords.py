from __future__ import annotations

import base64
import hashlib
import hmac


def constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def pbkdf2_sha256_hash(password: str, salt: bytes, iterations: int) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return base64.urlsafe_b64encode(dk).decode("utf-8").rstrip("=")


def verify_password(password: str, stored_hash: str) -> bool:
    stored_hash = (stored_hash or "").strip()
    if not stored_hash:
        return False

    if stored_hash.startswith("pbkdf2_sha256$"):
        parts = stored_hash.split("$")
        if len(parts) != 4:
            return False

        _, iter_s, salt_b64, hash_b64 = parts
        try:
            iterations = int(iter_s)
        except ValueError:
            return False

        try:
            salt = base64.urlsafe_b64decode(salt_b64 + "==")
        except Exception:
            return False

        calc = pbkdf2_sha256_hash(password, salt=salt, iterations=iterations)
        return constant_time_equals(calc, hash_b64)

    if stored_hash.startswith("sha256$"):
        expected = stored_hash.split("$", 1)[1]
        calc = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return constant_time_equals(calc, expected)

    if len(stored_hash) == 64 and all(
        c in "0123456789abcdef" for c in stored_hash.lower()
    ):
        calc = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return constant_time_equals(calc, stored_hash)

    return False

