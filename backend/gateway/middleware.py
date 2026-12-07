import json
from fastapi import Cookie, HTTPException
from shared.redis_client import redis_client

async def protect(session_id: str | None = Cookie(default=None)) -> dict:
    if not session_id:
        raise HTTPException(status_code=401, detail="Unauthorized: No session cookie")

    session_raw = await redis_client.get(f"session:{session_id}")
    if not session_raw:
        raise HTTPException(status_code=401, detail="Unauthorized: Session expired")

    # Returns parsed user dict (equivalent to setting req.user in Express)
    return json.loads(session_raw)
