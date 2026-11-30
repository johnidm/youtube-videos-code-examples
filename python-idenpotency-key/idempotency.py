# idempotency.py
from fastapi import Header, HTTPException


async def require_idempotency_key(
    idempotency_key: str | None = Header(default=None),
) -> str:
    """
    Reusable dependency: reject requests without an
    Idempotency-Key header.
    """
    if idempotency_key is None or not idempotency_key.strip():
        raise HTTPException(400, "Idempotency-Key header is required")
    return idempotency_key.strip()
