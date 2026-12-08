"""Shared internal credential; never sent to the browser or logged."""

import hmac
import os
import secrets
from pathlib import Path

from fastapi import Header, HTTPException


def internal_token():
    configured = os.getenv("INTERNAL_TOKEN")
    if configured:
        return configured
    path = Path(os.getenv("RUNTIME_DIR", "runtime")) / "internal.key"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return path.read_text().strip()
    with os.fdopen(fd, "w") as stream:
        stream.write(secrets.token_urlsafe(48))
    return path.read_text().strip()


def require_internal(x_internal_token: str = Header(default="")):
    if not x_internal_token or not hmac.compare_digest(
        x_internal_token, internal_token()
    ):
        raise HTTPException(401, "Internal authentication required")
