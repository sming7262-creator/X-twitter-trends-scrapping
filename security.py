import datetime
import json
import logging
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken


ENCRYPTED_PREFIX = "fernet:"
AUDIT_LOG_PATH = Path(os.getenv("SECURITY_AUDIT_LOG", "security_audit.log"))


def _get_fernet() -> Fernet:
    key = os.getenv("DATA_ENCRYPTION_KEY")
    if not key:
        raise RuntimeError(
            "DATA_ENCRYPTION_KEY is required. Generate one with "
            "`python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\"`."
        )
    return Fernet(key.encode("utf-8"))


def encrypt_value(value):
    payload = json.dumps(value, separators=(",", ":"), default=str).encode("utf-8")
    token = _get_fernet().encrypt(payload).decode("utf-8")
    return f"{ENCRYPTED_PREFIX}{token}"


def decrypt_value(value):
    if not isinstance(value, str) or not value.startswith(ENCRYPTED_PREFIX):
        return value

    token = value[len(ENCRYPTED_PREFIX) :].encode("utf-8")
    try:
        payload = _get_fernet().decrypt(token)
    except InvalidToken as exc:
        raise ValueError("Stored trend data could not be decrypted") from exc
    return json.loads(payload.decode("utf-8"))


def audit_log(event, **details):
    entry = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc)
        .isoformat()
        .replace("+00:00", "Z"),
        "event": event,
        **details,
    }
    AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT_LOG_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, sort_keys=True) + "\n")
    logging.info("security audit event=%s", event)
