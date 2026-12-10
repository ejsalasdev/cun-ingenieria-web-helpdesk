import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

import jwt

from helpdesk_api.core.config import get_settings
from helpdesk_api.core.exceptions import InvalidTokenError

_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using salted scrypt."""
    salt = secrets.token_hex(16)
    derived = hashlib.scrypt(
        plain_password.encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
    ).hex()
    return f"{salt}${derived}"


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored salted scrypt hash."""
    if "$" not in stored_hash:
        return False
    salt, expected_hex = stored_hash.split("$", maxsplit=1)
    candidate_hex = hashlib.scrypt(
        plain_password.encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
    ).hex()
    return hmac.compare_digest(candidate_hex, expected_hex)


def create_access_token(*, subject: str, role: str) -> str:
    """Create a signed JWT access token with expiration and role claim."""
    settings = get_settings()
    now = datetime.now(UTC)
    payload = {
        "sub": subject,
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, str]:
    """Decode and validate a JWT access token."""
    settings = get_settings()
    try:
        decoded: dict[str, str] = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.InvalidTokenError as exc:
        raise InvalidTokenError from exc

    if "sub" not in decoded or "role" not in decoded:
        raise InvalidTokenError
    return decoded
