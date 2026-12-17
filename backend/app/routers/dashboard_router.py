"""Dashboard summary & system configuration status endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..career_data import calculate_weighted_skill_gap
from ..config import get_settings
from ..database import get_db
from ..models import ResumeAnalysis, Roadmap, SavedResource, SkillAnalysis, User, UserProfile

router = APIRouter(tags=["Dashboard & System"])
settings = get_settings()


@router.get("/api/dashboard/summary")
def get_dashboard_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    latest_analysis = (
        db.query(SkillAnalysis)
        .filter(SkillAnalysis.user_id == current_user.id)
        .order_by(SkillAnalysis.created_at.desc())
        .first()
    )
    recent_analyses = (
        db.query(SkillAnalysis)
        .filter(SkillAnalysis.user_id == current_user.id)
        .order_by(SkillAnalysis.created_at.desc())
        .limit(5)
        .all()
    )
    roadmaps = (
        db.query(Roadmap)
        .filter(Roadmap.user_id == current_user.id)
        .order_by(Roadmap.updated_at.desc())
        .all()
    )
    saved_resources_count = db.query(SavedResource).filter(SavedResource.user_id == current_user.id).count()
    resumes_count = db.query(ResumeAnalysis).filter(ResumeAnalysis.user_id == current_user.id).count()

    # If user hasn't run an analysis yet, compute baseline from their profile (0 until skills/analysis exist)
    if latest_analysis:
        readiness_score = latest_analysis.readiness_score
        technical_score = latest_analysis.technical_score
        soft_skill_score = latest_analysis.soft_skill_score
        missing_count = len(latest_analysis.missing_skills or [])
        skill_comparison = latest_analysis.skill_comparison or []
        recommended_actions = latest_analysis.recommendations or []
    else:
        has_profile_skills = bool(
            profile
            and (
                (profile.technical_skills or [])
                or (profile.soft_skills or [])
                or (profile.programming_languages or [])
            )
        )
        baseline = calculate_weighted_skill_gap(
            desired_role=profile.desired_role if profile else "Full Stack Developer",
            technical_skills=(profile.technical_skills or []) if profile else [],
            soft_skills=(profile.soft_skills or []) if profile else [],
            programming_languages=(profile.programming_languages or []) if profile else [],
            experience_level=profile.experience_level if profile else "Beginner",
        )
        if has_profile_skills:
            readiness_score = baseline["readiness_score"]
            technical_score = baseline["technical_score"]
            soft_skill_score = baseline["soft_skill_score"]
            missing_count = len(baseline["missing_skills"])
        else:
            readiness_score = 0.0
            technical_score = 0.0
            soft_skill_score = 0.0
            missing_count = 0
        skill_comparison = baseline["skill_comparison"]
        recommended_actions = []

    avg_roadmap_completion = (
        round(sum(r.completion_percentage for r in roadmaps) / len(roadmaps), 1)
        if roadmaps
        else 0.0
    )

    return {
        "user": {
            "full_name": current_user.full_name,
            "desired_role": profile.desired_role if profile else "Full Stack Developer",
            "experience_level": profile.experience_level if profile else "Beginner",
        },
        "metrics": {
            "readiness_score": readiness_score,
            "technical_proficiency": technical_score,
            "soft_skill_proficiency": soft_skill_score,
            "missing_skills_count": missing_count,
            "roadmap_completion": avg_roadmap_completion,
            "weekly_goal_hours": profile.weekly_goal_hours if profile else 10,
            "completed_hours_this_week": profile.completed_hours_this_week if profile else 0.0,
            "saved_resources_count": saved_resources_count,
            "resumes_analyzed_count": resumes_count,
        },
        "skill_comparison": skill_comparison,
        "recommended_actions": recommended_actions,
        "recent_analyses": [
            {
                "id": a.id,
                "target_role": a.target_role,
                "readiness_score": a.readiness_score,
                "missing_count": len(a.missing_skills or []),
                "created_at": a.created_at,
            }
            for a in recent_analyses
        ],
        "active_roadmap": {
            "id": roadmaps[0].id,
            "title": roadmaps[0].title,
            "completion_percentage": roadmaps[0].completion_percentage,
            "total_weeks": roadmaps[0].total_weeks,
        }
        if roadmaps
        else None,
    }


@router.get("/api/config/status")
def get_api_config_status():
    """Return non-sensitive integration configuration status for the Settings page."""
    return {
        "ai_provider": "gemini",
        "ai_configured": settings.ai_configured,
        "google_oauth_configured": settings.google_oauth_configured,
        "esco_api": True,  # Public API
        "onet_configured": bool(settings.ONET_USERNAME and settings.ONET_PASSWORD),
        "github_configured": True,  # Works publicly; higher limit with GITHUB_TOKEN
    }
