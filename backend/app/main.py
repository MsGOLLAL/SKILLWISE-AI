"""FastAPI application entrypoint for SkillWise AI."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import Base, engine
from .routers import (
    auth_router,
    careers_router,
    chat_router,
    dashboard_router,
    profile_router,
    resources_router,
    resume_router,
    roadmap_router,
    skills_router,
)

settings = get_settings()

# Create database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SkillWise AI API",
    description="AI-Powered Personal Skill Gap Analyzer and Career Roadmap Generator",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(profile_router.router)
app.include_router(skills_router.router)
app.include_router(careers_router.router)
app.include_router(roadmap_router.router)
app.include_router(resume_router.router)
app.include_router(resources_router.router)
app.include_router(chat_router.router)
app.include_router(dashboard_router.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "SkillWise AI API"}
