"""User profile endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import User, UserProfile
from ..schemas import ProfileOut, ProfileUpdate

router = APIRouter(prefix="/api/profile", tags=["Profile"])


def _ensure_profile(db: Session, user: User) -> UserProfile:
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    if not profile:
        profile = UserProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@router.get("", response_model=ProfileOut)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _ensure_profile(db, current_user)
    return ProfileOut(
        user_id=current_user.id,
        full_name=current_user.full_name,
        email=current_user.email,
        education=profile.education,
        experience_level=profile.experience_level,
        desired_role=profile.desired_role,
        weekly_hours=profile.weekly_hours,
        technical_skills=profile.technical_skills or [],
        soft_skills=profile.soft_skills or [],
        programming_languages=profile.programming_languages or [],
        interests=profile.interests or [],
        bio=profile.bio or "",
        weekly_goal_hours=profile.weekly_goal_hours,
        completed_hours_this_week=profile.completed_hours_this_week,
    )


@router.put("", response_model=ProfileOut)
def update_profile(
    payload: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_profile(db, current_user)

    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.education is not None:
        profile.education = payload.education
    if payload.experience_level is not None:
        profile.experience_level = payload.experience_level
    if payload.desired_role is not None:
        profile.desired_role = payload.desired_role
    if payload.weekly_hours is not None:
        profile.weekly_hours = payload.weekly_hours
    if payload.technical_skills is not None:
        profile.technical_skills = [s.model_dump() for s in payload.technical_skills]
    if payload.soft_skills is not None:
        profile.soft_skills = [s.model_dump() for s in payload.soft_skills]
    if payload.programming_languages is not None:
        profile.programming_languages = payload.programming_languages
    if payload.interests is not None:
        profile.interests = payload.interests
    if payload.bio is not None:
        profile.bio = payload.bio
    if payload.weekly_goal_hours is not None:
        profile.weekly_goal_hours = payload.weekly_goal_hours
    if payload.completed_hours_this_week is not None:
        profile.completed_hours_this_week = payload.completed_hours_this_week

    db.commit()
    db.refresh(profile)
    db.refresh(current_user)

    return ProfileOut(
        user_id=current_user.id,
        full_name=current_user.full_name,
        email=current_user.email,
        education=profile.education,
        experience_level=profile.experience_level,
        desired_role=profile.desired_role,
        weekly_hours=profile.weekly_hours,
        technical_skills=profile.technical_skills or [],
        soft_skills=profile.soft_skills or [],
        programming_languages=profile.programming_languages or [],
        interests=profile.interests or [],
        bio=profile.bio or "",
        weekly_goal_hours=profile.weekly_goal_hours,
        completed_hours_this_week=profile.completed_hours_this_week,
    )
