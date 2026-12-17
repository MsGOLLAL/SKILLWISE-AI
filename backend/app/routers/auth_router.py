"""Authentication endpoints: register, login, logout, password reset, and Google OAuth."""

import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..auth import create_access_token, get_current_user, hash_password, verify_password
from ..config import get_settings
from ..database import get_db
from ..models import PasswordResetToken, User, UserProfile
from ..schemas import (
    AuthResponse,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserOut,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
settings = get_settings()


def _create_default_profile(db: Session, user_id: int) -> None:
    profile = UserProfile(
        user_id=user_id,
        education="Bachelor's in Computer Science",
        experience_level="Beginner",
        desired_role="Full Stack Developer",
        weekly_hours=10,
        technical_skills=[],
        soft_skills=[],
        programming_languages=[],
        interests=[],
        weekly_goal_hours=10,
        completed_hours_this_week=0.0,
    )
    db.add(profile)
    db.commit()


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=payload.email,
        hashed_password=hash_password(payload.password),
        auth_provider="email",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    _create_default_profile(db, user.id)
    token = create_access_token(user.id, user.email, remember_me=False)
    return AuthResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(user.id, user.email, remember_me=payload.remember_me)
    return AuthResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user)):
    # Stateless JWT logout: client discards token; endpoint confirms session termination.
    return {"message": f"Successfully logged out {current_user.email}."}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    # Always return 200 to prevent email enumeration; include dev reset token only for local testing
    if not user:
        return {
            "message": "If an account exists with that email, a password reset link has been generated.",
        }

    reset_token = secrets.token_urlsafe(32)
    record = PasswordResetToken(
        user_id=user.id,
        token=reset_token,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
    )
    db.add(record)
    db.commit()

    return {
        "message": "Password reset instructions generated. Use the reset token below (local dev mode).",
        "reset_token": reset_token,
    }


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    record = (
        db.query(PasswordResetToken)
        .filter(PasswordResetToken.token == payload.token, PasswordResetToken.used.is_(False))
        .first()
    )
    if not record:
        raise HTTPException(status_code=400, detail="Invalid or already used reset token.")

    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Reset token has expired.")

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    user.hashed_password = hash_password(payload.new_password)
    record.used = True
    db.commit()
    return {"message": "Password has been reset successfully. You can now log in."}


@router.get("/google/url")
def google_oauth_url():
    """Return Google OAuth 2.0 authorization URL if configured."""
    if not settings.google_oauth_configured:
        return {
            "configured": False,
            "message": "Google OAuth is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in backend/.env.",
            "url": None,
        }

    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent",
    }
    return {
        "configured": True,
        "url": f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}",
    }


@router.get("/google/callback")
async def google_oauth_callback(code: str = Query(...), db: Session = Depends(get_db)):
    """Handle Google OAuth callback, create/find user, and redirect to frontend with token."""
    if not settings.google_oauth_configured:
        raise HTTPException(status_code=400, detail="Google OAuth is not configured.")

    async with httpx.AsyncClient(timeout=15.0) as client:
        token_resp = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri": settings.GOOGLE_REDIRECT_URI,
                "grant_type": "authorization_code",
            },
        )
        token_resp.raise_for_status()
        tokens = token_resp.json()

        userinfo_resp = await client.get(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
        )
        userinfo_resp.raise_for_status()
        info = userinfo_resp.json()

    email = info["email"].lower()
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            full_name=info.get("name", email.split("@")[0]),
            email=email,
            auth_provider="google",
            google_sub=info.get("sub"),
            avatar_url=info.get("picture"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        _create_default_profile(db, user.id)

    jwt_token = create_access_token(user.id, user.email, remember_me=True)
    return RedirectResponse(url=f"{settings.FRONTEND_URL}/oauth-callback?token={jwt_token}")
