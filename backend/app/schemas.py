"""Pydantic schemas for request validation and typed API responses."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator
import re


EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# --- Auth ---
class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not EMAIL_REGEX.match(v):
            raise ValueError("Please enter a valid email address.")
        return v

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match.")
        return v


class LoginRequest(BaseModel):
    email: str
    password: str
    remember_me: bool = False

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class ForgotPasswordRequest(BaseModel):
    email: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10)
    new_password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("Passwords do not match.")
        return v


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    auth_provider: str
    avatar_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Profile ---
class SkillInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    proficiency: int = Field(default=50, ge=0, le=100)


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    education: Optional[str] = None
    experience_level: Optional[str] = None
    desired_role: Optional[str] = None
    weekly_hours: Optional[int] = Field(default=None, ge=1, le=80)
    technical_skills: Optional[List[SkillInput]] = None
    soft_skills: Optional[List[SkillInput]] = None
    programming_languages: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    bio: Optional[str] = None
    weekly_goal_hours: Optional[int] = Field(default=None, ge=1, le=80)
    completed_hours_this_week: Optional[float] = Field(default=None, ge=0, le=100)


class ProfileOut(BaseModel):
    user_id: int
    full_name: str
    email: str
    education: str
    experience_level: str
    desired_role: str
    weekly_hours: int
    technical_skills: List[Dict[str, Any]]
    soft_skills: List[Dict[str, Any]]
    programming_languages: List[str]
    interests: List[str]
    bio: str
    weekly_goal_hours: int
    completed_hours_this_week: float

    class Config:
        from_attributes = True


# --- Skill Gap Analysis ---
class SkillAnalyzeRequest(BaseModel):
    education: str = Field(default="Bachelor's Degree")
    technical_skills: List[SkillInput] = Field(default_factory=list)
    soft_skills: List[SkillInput] = Field(default_factory=list)
    programming_languages: List[str] = Field(default_factory=list)
    experience_level: str = Field(default="Beginner")
    desired_role: str = Field(..., min_length=2, max_length=120)
    weekly_hours: int = Field(default=10, ge=1, le=80)
    interests: List[str] = Field(default_factory=list)


# --- Roadmap ---
class RoadmapGenerateRequest(BaseModel):
    target_role: str = Field(..., min_length=2, max_length=120)
    weekly_hours: int = Field(default=10, ge=1, le=80)
    experience_level: str = Field(default="Beginner")
    missing_skills: List[str] = Field(default_factory=list)
    analysis_id: Optional[int] = None


class ProgressUpdateRequest(BaseModel):
    roadmap_id: int
    milestone_id: str
    completed: bool
    hours_logged: Optional[float] = Field(default=0.0, ge=0, le=40)


# --- Chat ---
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


# --- Saved Items ---
class SaveResourceRequest(BaseModel):
    title: str
    url: str
    source: str
    category: str = "General"
    description: str = ""
