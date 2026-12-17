"""Occupational data integration with ESCO public REST API and optional O*NET Web Services."""

from typing import Any, Dict, List
import httpx
from sqlalchemy.orm import Session

from ..config import get_settings
from .cache_service import get_cached_response, set_cached_response

settings = get_settings()

ESCO_SEARCH_URL = "https://ec.europa.eu/esco/api/search"
ONET_SEARCH_URL = "https://services.onetcenter.org/ws/online/search"


async def fetch_esco_occupation_data(db: Session, query: str) -> Dict[str, Any]:
    """Query ESCO public API for occupation descriptions and URIs (cached 24h)."""
    cache_key = f"esco:occ:{query.strip().lower()}"
    cached = get_cached_response(db, cache_key)
    if cached is not None:
        return cached

    params = {
        "text": query,
        "type": "occupation",
        "language": "en",
        "limit": 3,
    }
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(ESCO_SEARCH_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
            results = data.get("_embedded", {}).get("results", [])
            formatted: List[Dict[str, Any]] = []
            for item in results:
                formatted.append({
                    "title": item.get("title", ""),
                    "uri": item.get("uri", ""),
                    "className": item.get("className", "Occupation"),
                    "source": "ESCO API",
                })
            payload = {
                "source": "ESCO API",
                "available": True,
                "results": formatted,
            }
            set_cached_response(db, cache_key, payload, ttl_hours=24)
            return payload
    except Exception as exc:
        return {
            "source": "ESCO API",
            "available": False,
            "error": f"ESCO API request failed: {type(exc).__name__}",
            "results": [],
        }


async def fetch_onet_occupation_data(db: Session, query: str) -> Dict[str, Any]:
    """Query O*NET Web Services if credentials are configured."""
    if not (settings.ONET_USERNAME and settings.ONET_PASSWORD):
        return {
            "source": "O*NET Web Services",
            "configured": False,
            "message": "Set ONET_USERNAME and ONET_PASSWORD in backend/.env to enable O*NET enrichment.",
            "results": [],
        }

    cache_key = f"onet:occ:{query.strip().lower()}"
    cached = get_cached_response(db, cache_key)
    if cached is not None:
        return cached

    try:
        async with httpx.AsyncClient(
            timeout=10.0,
            auth=(settings.ONET_USERNAME, settings.ONET_PASSWORD),
            headers={"Accept": "application/json"},
        ) as client:
            resp = await client.get(ONET_SEARCH_URL, params={"keyword": query})
            resp.raise_for_status()
            data = resp.json()
            occupations = data.get("occupation", [])[:3]
            payload = {
                "source": "O*NET Web Services",
                "configured": True,
                "results": [
                    {"code": o.get("code"), "title": o.get("title"), "href": o.get("href")}
                    for o in occupations
                ],
            }
            set_cached_response(db, cache_key, payload, ttl_hours=24)
            return payload
    except Exception as exc:
        return {
            "source": "O*NET Web Services",
            "configured": True,
            "error": f"O*NET API error: {type(exc).__name__}",
            "results": [],
        }
