"""Database-backed TTL cache for external API responses."""

from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from sqlalchemy.orm import Session
from ..models import ApiCache


def get_cached_response(db: Session, cache_key: str) -> Optional[Any]:
    """Return cached JSON payload if present and not expired."""
    record = db.query(ApiCache).filter(ApiCache.cache_key == cache_key).first()
    if not record:
        return None
    now = datetime.now(timezone.utc)
    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < now:
        db.delete(record)
        db.commit()
        return None
    return record.payload


def set_cached_response(db: Session, cache_key: str, payload: Any, ttl_hours: int = 6) -> None:
    """Store or update a cached JSON payload with a TTL."""
    expires_at = datetime.now(timezone.utc) + timedelta(hours=ttl_hours)
    record = db.query(ApiCache).filter(ApiCache.cache_key == cache_key).first()
    if record:
        record.payload = payload
        record.expires_at = expires_at
    else:
        record = ApiCache(cache_key=cache_key, payload=payload, expires_at=expires_at)
        db.add(record)
    db.commit()
