"""Personalized Career Roadmap Generator & Progress Tracking."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import Roadmap, User, UserProfile
from ..schemas import ProgressUpdateRequest, RoadmapGenerateRequest
from ..services.ai_service import generate_career_roadmap

router = APIRouter(tags=["Career Roadmap & Progress"])


def _compute_completion(levels: list) -> float:
    total = 0
    done = 0
    for lvl in levels:
        for m in lvl.get("milestones", []):
            total += 1
            if m.get("completed"):
                done += 1
    return round((done / total) * 100, 1) if total > 0 else 0.0


@router.post("/api/roadmap/generate")
async def create_roadmap(
    payload: RoadmapGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    gen = await generate_career_roadmap(
        target_role=payload.target_role,
        weekly_hours=payload.weekly_hours,
        experience_level=payload.experience_level,
        missing_skills=payload.missing_skills,
    )

    roadmap = Roadmap(
        user_id=current_user.id,
        title=f"{payload.target_role} Learning Roadmap",
        target_role=payload.target_role,
        weekly_hours=payload.weekly_hours,
        total_weeks=gen["total_weeks"],
        levels=gen["levels"],
        completion_percentage=0.0,
        ai_source=gen["ai_source"],
    )
    db.add(roadmap)
    db.commit()
    db.refresh(roadmap)

    return {
        "id": roadmap.id,
        "title": roadmap.title,
        "target_role": roadmap.target_role,
        "weekly_hours": roadmap.weekly_hours,
        "total_weeks": roadmap.total_weeks,
        "levels": roadmap.levels,
        "completion_percentage": roadmap.completion_percentage,
        "ai_source": roadmap.ai_source,
        "ai_configured": gen["ai_configured"],
        "created_at": roadmap.created_at,
    }


@router.get("/api/roadmaps")
def list_roadmaps(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Roadmap)
        .filter(Roadmap.user_id == current_user.id)
        .order_by(Roadmap.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "title": r.title,
            "target_role": r.target_role,
            "weekly_hours": r.weekly_hours,
            "total_weeks": r.total_weeks,
            "levels": r.levels,
            "completion_percentage": r.completion_percentage,
            "ai_source": r.ai_source,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.delete("/api/roadmaps/{roadmap_id}")
def delete_roadmap(
    roadmap_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    roadmap = db.query(Roadmap).filter(Roadmap.id == roadmap_id, Roadmap.user_id == current_user.id).first()
    if not roadmap:
        raise HTTPException(status_code=404, detail="Roadmap not found.")
    db.delete(roadmap)
    db.commit()
    return {"message": "Roadmap deleted."}


@router.put("/api/progress")
def update_progress(
    payload: ProgressUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.id == payload.roadmap_id, Roadmap.user_id == current_user.id)
        .first()
    )
    if not roadmap:
        raise HTTPException(status_code=404, detail="Roadmap not found.")

    updated = False
    new_levels = []
    for lvl in (roadmap.levels or []):
        lvl_copy = dict(lvl)
        milestones = []
        for m in lvl_copy.get("milestones", []):
            m_copy = dict(m)
            if m_copy.get("id") == payload.milestone_id:
                m_copy["completed"] = payload.completed
                updated = True
            milestones.append(m_copy)
        lvl_copy["milestones"] = milestones
        new_levels.append(lvl_copy)

    if not updated:
        raise HTTPException(status_code=404, detail="Milestone not found in roadmap.")

    roadmap.levels = new_levels
    roadmap.completion_percentage = _compute_completion(new_levels)

    if payload.hours_logged and payload.hours_logged > 0:
        profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
        if profile:
            profile.completed_hours_this_week = round(
                (profile.completed_hours_this_week or 0.0) + payload.hours_logged, 1
            )

    db.commit()
    db.refresh(roadmap)

    return {
        "roadmap_id": roadmap.id,
        "completion_percentage": roadmap.completion_percentage,
        "levels": roadmap.levels,
    }
