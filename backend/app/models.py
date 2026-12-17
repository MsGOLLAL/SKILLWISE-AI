"""SQLAlchemy ORM models for SkillWise AI."""

from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from .database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=True)  # Nullable for OAuth-only accounts
    auth_provider = Column(String(30), default="email", nullable=False)
    google_sub = Column(String(255), unique=True, nullable=True)
    avatar_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    analyses = relationship("SkillAnalysis", back_populates="user", cascade="all, delete-orphan")
    roadmaps = relationship("Roadmap", back_populates="user", cascade="all, delete-orphan")
    resumes = relationship("ResumeAnalysis", back_populates="user", cascade="all, delete-orphan")
    saved_resources = relationship("SavedResource", back_populates="user", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="user", cascade="all, delete-orphan")


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token = Column(String(128), unique=True, index=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    education = Column(String(150), default="Bachelor's in Computer Science")
    experience_level = Column(String(60), default="Beginner")
    desired_role = Column(String(120), default="Full Stack Developer")
    weekly_hours = Column(Integer, default=10)
    technical_skills = Column(JSON, default=list)       # [{"name": "Python", "proficiency": 70}]
    soft_skills = Column(JSON, default=list)            # [{"name": "Communication", "proficiency": 75}]
    programming_languages = Column(JSON, default=list)  # ["Python", "JavaScript"]
    interests = Column(JSON, default=list)              # ["Web Development", "Cloud"]
    bio = Column(Text, default="")
    weekly_goal_hours = Column(Integer, default=10)
    completed_hours_this_week = Column(Float, default=0.0)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="profile")


class SkillAnalysis(Base):
    __tablename__ = "skill_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    target_role = Column(String(120), nullable=False)
    readiness_score = Column(Float, nullable=False)
    technical_score = Column(Float, default=0.0)
    soft_skill_score = Column(Float, default=0.0)
    existing_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    improvement_skills = Column(JSON, default=list)
    skill_comparison = Column(JSON, default=list)  # For radar/bar charts
    recommendations = Column(JSON, default=list)
    methodology_notes = Column(Text, default="")
    ai_source = Column(String(60), default="weighted-algorithm")
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="analyses")


class Roadmap(Base):
    __tablename__ = "roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    target_role = Column(String(120), nullable=False)
    weekly_hours = Column(Integer, default=10)
    total_weeks = Column(Integer, default=12)
    levels = Column(JSON, default=list)  # Beginner, Intermediate, Advanced, Industry-ready with milestones
    completion_percentage = Column(Float, default=0.0)
    ai_source = Column(String(60), default="structured-curriculum")
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="roadmaps")


class ResumeAnalysis(Base):
    __tablename__ = "resume_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)
    target_role = Column(String(120), nullable=False)
    match_score = Column(Float, nullable=False)
    extracted_data = Column(JSON, default=dict)
    missing_keywords = Column(JSON, default=list)
    skill_suggestions = Column(JSON, default=list)
    resume_recommendations = Column(JSON, default=list)
    project_suggestions = Column(JSON, default=list)
    ai_source = Column(String(60), default="parser")
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="resumes")


class SavedResource(Base):
    __tablename__ = "saved_resources"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    url = Column(String(500), nullable=False)
    source = Column(String(60), nullable=False)  # youtube, github, course
    category = Column(String(100), default="General")
    description = Column(Text, default="")
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="saved_resources")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)  # "user" | "assistant"
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="chat_messages")


class ApiCache(Base):
    __tablename__ = "api_cache"

    id = Column(Integer, primary_key=True, index=True)
    cache_key = Column(String(255), unique=True, index=True, nullable=False)
    payload = Column(JSON, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
