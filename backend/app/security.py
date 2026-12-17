import base64
import hashlib
import hmac
import os
from datetime import timedelta

import jwt

from .config import settings
from .timeutil import utcnow

_N, _R, _P = 2 ** 14, 8, 1


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P, dklen=32, maxmem=64 * 1024 * 1024)
    return "scrypt${}${}${}${}${}".format(_N, _R, _P, base64.b64encode(salt).decode(), base64.b64encode(dk).decode())


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, n, r, p, salt_b64, dk_b64 = stored.split("$")
        if scheme != "scrypt":
            return False
        salt, expected = base64.b64decode(salt_b64), base64.b64decode(dk_b64)
        dk = hashlib.scrypt(password.encode(), salt=salt, n=int(n), r=int(r), p=int(p),
                            dklen=len(expected), maxmem=64 * 1024 * 1024)
        return hmac.compare_digest(dk, expected)
    except Exception:
        return False


# Used to keep login timing similar when the email does not exist.
DUMMY_HASH = hash_password("dummy-password-for-timing")


def create_token(user_id: int, expires_minutes: int, token_type: str = "access", extra: dict | None = None) -> str:
    now = utcnow()
    payload = {"sub": str(user_id), "type": token_type, "iat": now, "exp": now + timedelta(minutes=expires_minutes)}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str, expected_type: str = "access") -> dict:
    """Raises ValueError for any invalid/expired/wrong-type token."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except jwt.PyJWTError as exc:
        raise ValueError("Invalid or expired token") from exc
    if payload.get("type") != expected_type:
        raise ValueError("Wrong token type")
    return payload


def password_fingerprint(password_hash: str) -> str:
    """Binds a reset token to the current password so it is single-use."""
    return hashlib.sha256(password_hash.encode()).hexdigest()[:16]
