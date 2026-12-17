"""FastAPI application entrypoint for SkillWise AI."""

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import BASE_DIR, get_settings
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


# Serve the built React frontend (production / Docker). In development the
# Vite dev server on port 5173 serves the frontend instead.
FRONTEND_DIST = Path(os.getenv("FRONTEND_DIST", BASE_DIR.parent / "frontend" / "dist")).resolve()

if (FRONTEND_DIST / "index.html").is_file():
    if (FRONTEND_DIST / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str):
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")
        candidate = (FRONTEND_DIST / full_path).resolve()
        if full_path and candidate.is_file() and FRONTEND_DIST in candidate.parents:
            return FileResponse(candidate)
        # Client-side routes (/dashboard, /analyzer, ...) all load the React app
        return FileResponse(FRONTEND_DIST / "index.html")
