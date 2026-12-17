"""Learning Resources endpoints (GitHub REST API, public YouTube feeds, and saved bookmarks)."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import SavedResource, User
from ..schemas import SaveResourceRequest
from ..services.resources_service import fetch_github_repositories, fetch_youtube_videos

router = APIRouter(prefix="/api/resources", tags=["Learning Resources"])


@router.get("")
async def get_resources(
    query: str = Query(default="Full Stack Developer"),
    db: Session = Depends(get_db),
):
    github = await fetch_github_repositories(db, query)
    youtube = await fetch_youtube_videos(db, query)
    return {
        "query": query,
        "github": github,
        "youtube": youtube,
    }


@router.post("/save")
def save_resource(
    payload: SaveResourceRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = SavedResource(
        user_id=current_user.id,
        title=payload.title,
        url=payload.url,
        source=payload.source,
        category=payload.category,
        description=payload.description,
    )
    db.add(res)
    db.commit()
    db.refresh(res)
    return {"message": "Resource saved.", "id": res.id}


@router.get("/saved")
def list_saved_resources(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(SavedResource)
        .filter(SavedResource.user_id == current_user.id)
        .order_by(SavedResource.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "title": r.title,
            "url": r.url,
            "source": r.source,
            "category": r.category,
            "description": r.description,
            "completed": r.completed,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.put("/saved/{resource_id}/toggle")
def toggle_resource_completed(
    resource_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = (
        db.query(SavedResource)
        .filter(SavedResource.id == resource_id, SavedResource.user_id == current_user.id)
        .first()
    )
    if not res:
        raise HTTPException(status_code=404, detail="Saved resource not found.")
    res.completed = not res.completed
    db.commit()
    return {"id": res.id, "completed": res.completed}


@router.delete("/saved/{resource_id}")
def delete_saved_resource(
    resource_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = (
        db.query(SavedResource)
        .filter(SavedResource.id == resource_id, SavedResource.user_id == current_user.id)
        .first()
    )
    if not res:
        raise HTTPException(status_code=404, detail="Saved resource not found.")
    db.delete(res)
    db.commit()
    return {"message": "Saved resource removed."}
