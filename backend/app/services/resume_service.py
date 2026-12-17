"""PDF resume parsing and role-matching service."""

import io
import re
from typing import Any, Dict
from pypdf import PdfReader

from ..career_data import get_career_by_title_or_slug

KNOWN_SKILLS = [
    "python", "javascript", "typescript", "react", "node.js", "nodejs", "sql", "postgresql",
    "mongodb", "docker", "kubernetes", "aws", "azure", "gcp", "terraform", "git", "linux",
    "machine learning", "deep learning", "pytorch", "tensorflow", "scikit-learn", "pandas",
    "numpy", "tableau", "power bi", "excel", "figma", "html", "css", "tailwind", "fastapi",
    "flask", "django", "java", "c++", "go", "rest", "graphql", "ci/cd", "siem", "wireshark",
    "splunk", "agile", "jira", "communication", "problem solving", "statistics", "probability",
]

CERT_KEYWORDS = ["aws certified", "azure", "comptia", "security+", "google cloud", "pmp", "scrum", "coursera", "udemy", "certified"]
EDU_KEYWORDS = ["bachelor", "master", "b.tech", "b.sc", "m.sc", "b.e", "m.tech", "phd", "university", "college", "computer science", "engineering"]


def extract_pdf_text(file_bytes: bytes) -> str:
    """Validate PDF signature and extract text using pypdf."""
    if not file_bytes.startswith(b"%PDF"):
        raise ValueError("Invalid PDF file. Please upload a valid .pdf document.")
    reader = PdfReader(io.BytesIO(file_bytes))
    pages_text = []
    for page in reader.pages[:15]:  # Cap pages for safety
        text = page.extract_text() or ""
        pages_text.append(text)
    full_text = "\n".join(pages_text).strip()
    if len(full_text) < 20:
        raise ValueError("Could not extract readable text from this PDF. Ensure it is not a scanned image-only PDF.")
    return full_text


def analyze_resume_text(raw_text: str, target_role: str) -> Dict[str, Any]:
    """Extract structured sections and compare against target career requirements."""
    lower_text = raw_text.lower()
    career = get_career_by_title_or_slug(target_role)

    # Extract technical skills found in resume
    extracted_skills = sorted({s for s in KNOWN_SKILLS if re.search(rf"\b{re.escape(s)}\b", lower_text)})

    # Extract lines matching education, experience, projects, certifications
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    education = [l for l in lines if any(k in l.lower() for k in EDU_KEYWORDS)][:5]
    certifications = [l for l in lines if any(k in l.lower() for k in CERT_KEYWORDS)][:5]

    projects = []
    for i, l in enumerate(lines):
        if "project" in l.lower() and len(l) < 120:
            projects.extend(lines[i + 1 : i + 4])
            break

    experience = []
    for i, l in enumerate(lines):
        if any(k in l.lower() for k in ["experience", "internship", "employment"]) and len(l) < 80:
            experience.extend(lines[i + 1 : i + 6])
            break

    # Compare against target career required skills
    required_tech = [s["name"] for s in career["technical_skills"]]
    matched = []
    missing_keywords = []

    for req in required_tech:
        req_tokens = [t.strip().lower() for t in req.replace("/", " ").replace("&", " ").replace("(", " ").replace(")", " ").split() if len(t.strip()) > 1]
        if req.lower() in lower_text or any(re.search(rf"\b{re.escape(tok)}\b", lower_text) for tok in req_tokens):
            matched.append(req)
        else:
            missing_keywords.append(req)

    match_score = round((len(matched) / len(required_tech)) * 100, 1) if required_tech else 0.0

    skill_suggestions = [
        f"Add measurable experience or coursework demonstrating {kw}."
        for kw in missing_keywords[:5]
    ]
    resume_recommendations = [
        "Use action verbs + quantified outcomes (e.g., 'Reduced API latency by 35%').",
        f"Tailor your summary section specifically for {career['title']} roles.",
        "Ensure all technical skills mentioned in projects also appear in a dedicated Skills section for ATS parsing.",
    ]
    if not certifications:
        resume_recommendations.append("Consider adding relevant certifications or verified micro-credentials.")

    project_suggestions = [
        f"Build an end-to-end {career['title']} project showcasing {', '.join(missing_keywords[:2] or career['tools'][:2])}.",
        "Deploy a live demo on GitHub with clear architecture documentation and automated tests.",
    ]

    return {
        "target_role": career["title"],
        "match_score": match_score,
        "extracted_data": {
            "technical_skills": extracted_skills,
            "matched_role_skills": matched,
            "education": education or ["Not explicitly detected"],
            "experience": experience[:5] or ["No formal experience section detected"],
            "projects": projects[:4] or ["No dedicated projects section detected"],
            "certifications": certifications or ["None detected"],
        },
        "missing_keywords": missing_keywords,
        "skill_suggestions": skill_suggestions,
        "resume_recommendations": resume_recommendations,
        "project_suggestions": project_suggestions,
    }
