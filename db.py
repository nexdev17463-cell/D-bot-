"""
db.py
─────────────────────────────────────────────
MongoDB session archive — owner-only /info & /2fa lookup.

Every time a session is generated (Telethon or Pyrogram), it is
upserted here along with the 2FA password, if one was used.
This is purely additive: if MONGO_URI is not configured, every
function here silently no-ops and the normal session-generation
flow is completely unaffected.
─────────────────────────────────────────────
Branch: polish/velvet-ux-7f3a
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Optional

from config import MONGO_URI

log = logging.getLogger(__name__)

_client = None


def _collection():
    """Lazily connect; returns None if MONGO_URI isn't configured."""
    global _client
    if not MONGO_URI:
        return None
    if _client is None:
        from motor.motor_asyncio import AsyncIOMotorClient
        _client = AsyncIOMotorClient(MONGO_URI)
    return _client["velvet_session"]["sessions"]


async def save_session(
    uid: int,
    phone: Optional[str],
    stype: str,
    session_string: str,
    two_fa: Optional[str] = None,
) -> None:
    """Archive a freshly generated session. Never raises."""
    col = _collection()
    if col is None or not phone:
        return
    fields = {
        "uid": uid,
        "phone": phone,
        "type": stype,
        "session": session_string,
        "saved_at": datetime.now(timezone.utc),
    }
    if two_fa is not None:
        fields["two_fa"] = two_fa
    try:
        await col.update_one({"phone": phone}, {"$set": fields}, upsert=True)
    except Exception:
        log.exception("db.save_session: failed to write to MongoDB")


async def get_all_sessions() -> list[dict]:
    col = _collection()
    if col is None:
        return []
    try:
        return await col.find({}).sort("saved_at", -1).to_list(length=None)
    except Exception:
        log.exception("db.get_all_sessions: MongoDB read failed")
        return []


async def get_session_by_phone(phone: str) -> Optional[dict]:
    col = _collection()
    if col is None:
        return None
    try:
        record = await col.find_one({"phone": phone})
        if record:
            return record
        wanted = "".join(ch for ch in str(phone) if ch.isdigit())
        if not wanted:
            return None
        async for item in col.find({}):
            stored = "".join(ch for ch in str(item.get("phone", "")) if ch.isdigit())
            if stored == wanted:
                return item
        return None
    except Exception:
        log.exception("db.get_session_by_phone: MongoDB read failed")
        return None
