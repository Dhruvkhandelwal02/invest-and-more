from datetime import datetime, timedelta, timezone
import json
from typing import Any
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.db_models import StockCache


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def get_cached(db: Session, cache_key: str) -> dict[str, Any] | None:
    """Return cached JSON payload if present and not expired; otherwise None."""
    entry = db.get(StockCache, cache_key)
    if not entry:
        return None

    now = datetime.now(timezone.utc)
    if _ensure_utc(entry.expires_at) <= now:
        return None

    try:
        return json.loads(entry.payload_json)
    except json.JSONDecodeError:
        return None


def set_cached(
    db: Session,
    cache_key: str,
    payload: dict[str, Any],
    ttl_seconds: int | None = None,
) -> None:
    """Store or update a JSON payload in SQLite with a TTL expiration timestamp."""
    ttl = ttl_seconds if ttl_seconds is not None else settings.CACHE_TTL_SECONDS
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(seconds=ttl)
    serialized = json.dumps(payload)

    entry = db.get(StockCache, cache_key)
    if entry:
        entry.payload_json = serialized
        entry.expires_at = expires_at
        entry.updated_at = now
    else:
        entry = StockCache(
            cache_key=cache_key,
            payload_json=serialized,
            expires_at=expires_at,
            updated_at=now,
        )
        db.add(entry)
    db.commit()


def get_cache_stats(db: Session) -> dict[str, int]:
    """Return total and currently active cached entries."""
    now = datetime.now(timezone.utc)
    entries = db.query(StockCache).all()
    active = sum(1 for e in entries if _ensure_utc(e.expires_at) > now)
    return {"total_entries": len(entries), "active_entries": active}
