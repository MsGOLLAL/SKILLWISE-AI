"""Skill Gap Analyzer endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..career_data import calculate_weighted_skill_gap
from ..database import get_db
from ..models import SkillAnalysis, User, UserProfile
from ..schemas import SkillAnalyzeRequest
from ..services.ai_service import generate_skill_recommendations

router = APIRouter(prefix="/api/skills", tags=["Skill Gap Analyzer"])


@router.post("/analyze")
async def analyze_skills(
    payload: SkillAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tech_list = [s.model_dump() for s in payload.technical_skills]
    soft_list = [s.model_dump() for s in payload.soft_skills]

    # Update user's profile with latest skills & target role
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if profile:
        profile.education = payload.education
        profile.experience_level = payload.experience_level
        profile.desired_role = payload.desired_role
        profile.weekly_hours = payload.weekly_hours
        profile.technical_skills = tech_list
        profile.soft_skills = soft_list
        profile.programming_languages = payload.programming_languages
        profile.interests = payload.interests

    result = calculate_weighted_skill_gap(
        desired_role=payload.desired_role,
        technical_skills=tech_list,
        soft_skills=soft_list,
        programming_languages=payload.programming_languages,
        experience_level=payload.experience_level,
    )

    ai_rec = await generate_skill_recommendations(
        target_role=result["career"]["title"],
        missing_skills=result["missing_skills"],
        improvement_skills=result["improvement_skills"],
        weekly_hours=payload.weekly_hours,
    )

    analysis = SkillAnalysis(
        user_id=current_user.id,
        target_role=result["career"]["title"],
        readiness_score=result["readiness_score"],
        technical_score=result["technical_score"],
        soft_skill_score=result["soft_skill_score"],
        existing_skills=result["existing_skills"],
        missing_skills=result["missing_skills"],
        improvement_skills=result["improvement_skills"],
        skill_comparison=result["skill_comparison"],
        recommendations=ai_rec["recommendations"],
        methodology_notes=result["methodology_notes"],
        ai_source=ai_rec["ai_source"],
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    return {
        "id": analysis.id,
        "target_role": analysis.target_role,
        "readiness_score": analysis.readiness_score,
        "technical_score": analysis.technical_score,
        "soft_skill_score": analysis.soft_skill_score,
        "existing_skills": analysis.existing_skills,
        "missing_skills": analysis.missing_skills,
        "improvement_skills": analysis.improvement_skills,
        "skill_comparison": analysis.skill_comparison,
        "recommendations": analysis.recommendations,
        "methodology_notes": analysis.methodology_notes,
        "ai_source": analysis.ai_source,
        "ai_configured": ai_rec["ai_configured"],
        "created_at": analysis.created_at,
    }


@router.get("/history")
def get_analysis_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(SkillAnalysis)
        .filter(SkillAnalysis.user_id == current_user.id)
        .order_by(SkillAnalysis.created_at.desc())
        .limit(15)
        .all()
    )
    return [
        {
            "id": r.id,
            "target_role": r.target_role,
            "readiness_score": r.readiness_score,
            "technical_score": r.technical_score,
            "soft_skill_score": r.soft_skill_score,
            "missing_count": len(r.missing_skills or []),
            "existing_count": len(r.existing_skills or []),
            "ai_source": r.ai_source,
            "created_at": r.created_at,
        }
        for r in rows
    ]
