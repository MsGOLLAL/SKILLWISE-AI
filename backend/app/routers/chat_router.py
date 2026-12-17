"""AI Career Assistant chat endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import ChatMessage, User, UserProfile
from ..schemas import ChatRequest
from ..services.ai_service import chat_with_career_assistant

router = APIRouter(prefix="/api/chat", tags=["AI Career Assistant"])


@router.get("/history")
def get_chat_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.created_at.asc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": m.id,
            "role": m.role,
            "content": m.content,
            "created_at": m.created_at,
        }
        for m in rows
    ]


@router.post("")
async def send_chat_message(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_msg = ChatMessage(user_id=current_user.id, role="user", content=payload.message.strip())
    db.add(user_msg)
    db.commit()

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    profile_ctx = {
        "education": profile.education if profile else "",
        "experience_level": profile.experience_level if profile else "Beginner",
        "desired_role": profile.desired_role if profile else "Full Stack Developer",
        "weekly_hours": profile.weekly_hours if profile else 10,
        "technical_skills": profile.technical_skills if profile else [],
        "programming_languages": profile.programming_languages if profile else [],
    }

    recent = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.created_at.desc())
        .limit(8)
        .all()
    )
    history = [{"role": m.role, "content": m.content} for m in reversed(recent)]

    ai_resp = await chat_with_career_assistant(payload.message.strip(), profile_ctx, history)

    assistant_msg = ChatMessage(user_id=current_user.id, role="assistant", content=ai_resp["reply"])
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return {
        "id": assistant_msg.id,
        "role": "assistant",
        "content": assistant_msg.content,
        "ai_configured": ai_resp["ai_configured"],
        "ai_source": ai_resp["ai_source"],
        "created_at": assistant_msg.created_at,
    }


@router.delete("/history")
def clear_chat_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(ChatMessage).filter(ChatMessage.user_id == current_user.id).delete()
    db.commit()
    return {"message": "Conversation history cleared."}
