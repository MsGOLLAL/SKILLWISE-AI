"""PDF Resume Analyzer endpoints."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import ResumeAnalysis, User
from ..services.resume_service import analyze_resume_text, extract_pdf_text

router = APIRouter(prefix="/api/resume", tags=["Resume Analyzer"])

MAX_PDF_BYTES = 5 * 1024 * 1024  # 5 MB


@router.post("/analyze")
async def analyze_resume(
    file: UploadFile = File(...),
    target_role: str = Form(default="Full Stack Developer"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files (.pdf) are supported.")

    contents = await file.read()
    if len(contents) > MAX_PDF_BYTES:
        raise HTTPException(status_code=400, detail="PDF file size exceeds the 5 MB limit.")

    try:
        raw_text = extract_pdf_text(contents)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    result = analyze_resume_text(raw_text, target_role)

    record = ResumeAnalysis(
        user_id=current_user.id,
        filename=file.filename,
        target_role=result["target_role"],
        match_score=result["match_score"],
        extracted_data=result["extracted_data"],
        missing_keywords=result["missing_keywords"],
        skill_suggestions=result["skill_suggestions"],
        resume_recommendations=result["resume_recommendations"],
        project_suggestions=result["project_suggestions"],
        ai_source="pypdf-role-matcher",
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "filename": record.filename,
        "target_role": record.target_role,
        "match_score": record.match_score,
        "extracted_data": record.extracted_data,
        "missing_keywords": record.missing_keywords,
        "skill_suggestions": record.skill_suggestions,
        "resume_recommendations": record.resume_recommendations,
        "project_suggestions": record.project_suggestions,
        "created_at": record.created_at,
    }


@router.get("/history")
def get_resume_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == current_user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .limit(10)
        .all()
    )
    return [
        {
            "id": r.id,
            "filename": r.filename,
            "target_role": r.target_role,
            "match_score": r.match_score,
            "missing_keywords": r.missing_keywords,
            "created_at": r.created_at,
        }
        for r in rows
    ]
