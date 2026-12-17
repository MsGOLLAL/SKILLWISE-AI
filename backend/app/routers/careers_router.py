"""Career Explorer endpoints with live ESCO/O*NET occupational enrichment."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..career_data import CAREER_CATALOG
from ..database import get_db
from ..services.esco_onet_service import fetch_esco_occupation_data, fetch_onet_occupation_data

router = APIRouter(prefix="/api/careers", tags=["Career Explorer"])


@router.get("")
def list_careers(domain: str = Query(default=""), search: str = Query(default="")):
    items = CAREER_CATALOG
    if domain:
        items = [c for c in items if c["domain"].lower() == domain.lower()]
    if search:
        q = search.lower()
        items = [
            c for c in items
            if q in c["title"].lower() or q in c["description"].lower() or any(q in s["name"].lower() for s in c["technical_skills"])
        ]
    return {"careers": items, "total": len(items)}


@router.get("/{slug}")
async def get_career_detail(slug: str, db: Session = Depends(get_db)):
    career = None
    for c in CAREER_CATALOG:
        if c["slug"] == slug:
            career = c
            break
    if not career:
        raise HTTPException(status_code=404, detail="Career role not found.")

    esco_data = await fetch_esco_occupation_data(db, career["esco_query"])
    onet_data = await fetch_onet_occupation_data(db, career["title"])
    return {
        **career,
        "esco_data": esco_data,
        "onet_data": onet_data,
    }
