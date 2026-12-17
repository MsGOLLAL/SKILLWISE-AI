"""Google Gemini integration with structured JSON validation."""

import asyncio
import json
import logging
import re
import uuid
from typing import Any, Dict, List, Optional
import httpx

from ..config import get_settings
from ..career_data import get_career_by_title_or_slug

logger = logging.getLogger(__name__)
settings = get_settings()

GEMINI_FALLBACK_MODELS = [
    "gemini-3.1-flash-lite-preview",
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    "gemma-4-26b-a4b-it",
]


def _clean_chat_text(text: str) -> str:
    """Strip markdown asterisks and bracketed markdown links for clean plain-text UI display."""
    cleaned = text.replace("\r\n", "\n")
    # Convert [label](url) -> label (url)
    cleaned = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", cleaned)
    # Convert markdown bullet lines starting with * -> -
    cleaned = re.sub(r"(?m)^\s*\*\s+", "- ", cleaned)
    # Remove bold/italic asterisks and any stray stars
    cleaned = cleaned.replace("**", "").replace("*", "")
    # Strip markdown heading hashes at line start
    cleaned = re.sub(r"(?m)^\s*#{1,6}\s+", "", cleaned)
    return cleaned.strip()


def _extract_json(text: str) -> Dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return json.loads(cleaned)


async def _post_gemini_model(
    client: httpx.AsyncClient,
    model: str,
    payload: Dict[str, Any],
) -> str:
    # The key goes in a header, never in the URL, so it can't leak into error messages or logs
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {"x-goog-api-key": settings.GEMINI_API_KEY}
    resp = await client.post(url, json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


async def _call_gemini_raw(prompt: str, json_mode: bool = True, max_output_tokens: Optional[int] = None) -> str:
    candidate_models = [
        m for m in dict.fromkeys([settings.GEMINI_MODEL, *GEMINI_FALLBACK_MODELS]) if m
    ]
    if not candidate_models:
        raise RuntimeError("No Gemini model configured")

    gen_cfg: Dict[str, Any] = {"temperature": 0.4}
    if json_mode:
        gen_cfg["responseMimeType"] = "application/json"
    if max_output_tokens is not None:
        gen_cfg["maxOutputTokens"] = max_output_tokens

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": gen_cfg,
    }

    last_error: Optional[Exception] = None
    async with httpx.AsyncClient(timeout=15.0) as client:
        # Hedged requests: launch primary first, stagger backup if primary is slow or fails
        active_tasks: Dict[asyncio.Task[str], str] = {}
        next_idx = 0

        def launch_next() -> bool:
            nonlocal next_idx
            if next_idx >= len(candidate_models):
                return False
            model = candidate_models[next_idx]
            next_idx += 1
            task = asyncio.create_task(_post_gemini_model(client, model, payload))
            active_tasks[task] = model
            return True

        launch_next()
        try:
            while active_tasks:
                hedge_timeout = 3.5 if next_idx < len(candidate_models) else None
                done, _ = await asyncio.wait(
                    active_tasks.keys(),
                    timeout=hedge_timeout,
                    return_when=asyncio.FIRST_COMPLETED,
                )
                for task in done:
                    model = active_tasks.pop(task)
                    try:
                        return task.result()
                    except Exception as exc:
                        logger.warning("Gemini model %s failed: %r", model, exc)
                        last_error = exc
                # Either timed out waiting for hedge_timeout or a task failed: launch next fallback
                if not done or not active_tasks:
                    launch_next()
        finally:
            for pending in active_tasks:
                pending.cancel()
            if active_tasks:
                await asyncio.gather(*active_tasks.keys(), return_exceptions=True)

    if last_error is not None:
        raise last_error
    raise RuntimeError("No Gemini model succeeded")


async def _call_gemini_json(prompt: str) -> Dict[str, Any]:
    text = await _call_gemini_raw(prompt, json_mode=True)
    return _extract_json(text)


async def _call_ai_json(prompt: str) -> Optional[Dict[str, Any]]:
    """Call Gemini and return parsed JSON, or None if unconfigured/failed."""
    if not settings.ai_configured:
        return None
    try:
        return await _call_gemini_json(prompt)
    except Exception:
        return None


async def generate_skill_recommendations(
    target_role: str,
    missing_skills: List[Dict[str, Any]],
    improvement_skills: List[Dict[str, Any]],
    weekly_hours: int,
) -> Dict[str, Any]:
    """Generate personalized recommendations via AI API or deterministic fallback."""
    missing_names = [s["name"] for s in missing_skills[:6]]
    improve_names = [s["name"] for s in improvement_skills[:5]]

    if settings.ai_configured:
        prompt = (
            f"Target role: {target_role}. Weekly study time: {weekly_hours} hours. "
            f"Missing skills: {missing_names}. Skills needing improvement: {improve_names}. "
            f"Return JSON with key 'recommendations' as a list of 4 objects, each having "
            f"'title', 'priority' (High/Medium/Low), 'action', and 'estimated_weeks'."
        )
        ai_res = await _call_ai_json(prompt)
        if ai_res and isinstance(ai_res.get("recommendations"), list):
            return {
                "recommendations": ai_res["recommendations"][:5],
                "ai_source": "gemini-api",
                "ai_configured": True,
            }

    # Deterministic structured recommendations when AI key is not set
    recs = []
    for item in missing_skills[:3]:
        recs.append({
            "title": f"Master {item['name']}",
            "priority": item["importance"],
            "action": f"Dedicate {max(2, weekly_hours // 3)} hrs/week to hands-on {item['name']} fundamentals and build a small portfolio module.",
            "estimated_weeks": 3 if item["importance"] == "High" else 2,
        })
    for item in improvement_skills[:2]:
        recs.append({
            "title": f"Level up {item['name']} ({item['current_proficiency']}% -> {item['required_proficiency']}%)",
            "priority": item["importance"],
            "action": f"Bridge the {item['gap']}% gap in {item['name']} through targeted practice challenges and code reviews.",
            "estimated_weeks": 2,
        })
    if not recs:
        recs.append({
            "title": f"Build Capstone Portfolio for {target_role}",
            "priority": "High",
            "action": "Your core skills meet target benchmarks. Focus on end-to-end system design and mock technical interviews.",
            "estimated_weeks": 2,
        })

    return {
        "recommendations": recs,
        "ai_source": "weighted-benchmark",
        "ai_configured": settings.ai_configured,
    }


def _build_structured_roadmap_levels(
    target_role: str,
    weekly_hours: int,
    missing_skills: List[str],
) -> List[Dict[str, Any]]:
    """Build a structured 4-level roadmap when AI API is not configured."""
    career = get_career_by_title_or_slug(target_role)
    all_skills = [s["name"] for s in career["technical_skills"]]
    prioritized = list(dict.fromkeys(missing_skills + all_skills))

    chunks = [
        prioritized[0:2] or [all_skills[0]],
        prioritized[2:4] or [all_skills[min(1, len(all_skills) - 1)]],
        prioritized[4:6] or [all_skills[min(2, len(all_skills) - 1)]],
        career["tools"][:3],
    ]

    level_defs = [
        ("Beginner", "Foundations & Core Concepts", max(2, round(12 / max(weekly_hours, 4)) + 1)),
        ("Intermediate", "Applied Development & Workflows", max(3, round(16 / max(weekly_hours, 4)) + 1)),
        ("Advanced", "Architecture, Scale & Optimization", max(3, round(18 / max(weekly_hours, 4)) + 1)),
        ("Industry-Ready", "Capstone, Portfolio & Interview Prep", 2),
    ]

    levels = []
    for idx, (level_name, subtitle, weeks) in enumerate(level_defs):
        skills_for_level = chunks[idx]
        milestones = []
        for s_idx, skill in enumerate(skills_for_level):
            milestones.append({
                "id": f"m-{idx+1}-{s_idx+1}-{uuid.uuid4().hex[:6]}",
                "title": f"{skill} Mastery",
                "skills": [skill],
                "courses": [
                    f"{skill} Complete Practical Guide",
                    f"Applied {skill} for {career['title']}",
                ],
                "duration": f"{max(1, weeks // len(skills_for_level))} week(s) (~{weekly_hours} hrs/wk)",
                "assignments": [
                    f"Complete 3 guided exercises applying {skill} to real datasets or workflows.",
                ],
                "mini_project": f"Build a focused {skill} mini-project tailored for a {career['title']} portfolio.",
                "resources": [
                    f"Official {skill} Documentation",
                    f"Open-source {skill} starter repositories on GitHub",
                ],
                "completed": False,
            })
        levels.append({
            "level": level_name,
            "subtitle": subtitle,
            "estimated_weeks": weeks,
            "milestones": milestones,
        })
    return levels


async def generate_career_roadmap(
    target_role: str,
    weekly_hours: int,
    experience_level: str,
    missing_skills: List[str],
) -> Dict[str, Any]:
    """Generate a 4-level career roadmap using AI API if configured, else structured curriculum."""
    if settings.ai_configured:
        prompt = (
            f"Create a personalized 4-level career learning roadmap for a {experience_level} aiming to become a {target_role} "
            f"with {weekly_hours} hours/week available. Priority missing skills: {missing_skills[:8]}. "
            f"Return JSON with 'total_weeks' (int) and 'levels' (array of 4 objects for levels: "
            f"'Beginner', 'Intermediate', 'Advanced', 'Industry-Ready'). Each level object must have "
            f"'level', 'subtitle', 'estimated_weeks', and 'milestones' (array of 2 objects). "
            f"Each milestone must have 'id' (unique string), 'title', 'skills' (list), 'courses' (list), "
            f"'duration' (string), 'assignments' (list), 'mini_project' (string), 'resources' (list), 'completed' (false)."
        )
        ai_res = await _call_ai_json(prompt)
        if ai_res and isinstance(ai_res.get("levels"), list) and len(ai_res["levels"]) >= 2:
            # Ensure every milestone starts uncompleted (0%) regardless of AI output
            for lvl in ai_res["levels"]:
                for m in lvl.get("milestones", []):
                    m.setdefault("id", f"m-{uuid.uuid4().hex[:8]}")
                    m["completed"] = False
            total_weeks = int(ai_res.get("total_weeks") or sum(int(l.get("estimated_weeks", 3)) for l in ai_res["levels"]))
            return {
                "levels": ai_res["levels"],
                "total_weeks": total_weeks,
                "ai_source": "gemini-api",
                "ai_configured": True,
            }

    levels = _build_structured_roadmap_levels(target_role, weekly_hours, missing_skills)
    total_weeks = sum(lvl["estimated_weeks"] for lvl in levels)
    return {
        "levels": levels,
        "total_weeks": total_weeks,
        "ai_source": "structured-curriculum",
        "ai_configured": settings.ai_configured,
    }


async def chat_with_career_assistant(
    message: str,
    profile_context: Dict[str, Any],
    history: List[Dict[str, str]],
) -> Dict[str, Any]:
    """Answer career questions using configured AI API with sanitized profile context."""
    # Sanitize profile context (never send email, password, or PII)
    safe_context = {
        "education": profile_context.get("education", ""),
        "experience_level": profile_context.get("experience_level", ""),
        "desired_role": profile_context.get("desired_role", ""),
        "weekly_hours": profile_context.get("weekly_hours", 10),
        "technical_skills": [s.get("name") for s in profile_context.get("technical_skills", [])],
        "programming_languages": profile_context.get("programming_languages", []),
    }

    if not settings.ai_configured:
        return {
            "reply": (
                "AI Career Assistant is currently running in configuration-required mode because no "
                "`GEMINI_API_KEY` is configured in `backend/.env`.\n\n"
                f"Based on your profile (Target Role: **{safe_context['desired_role']}**, "
                f"Experience: **{safe_context['experience_level']}**), you can:\n"
                "1. Run a **Skill Gap Analysis** to calculate your weighted readiness score.\n"
                "2. Generate a **Career Roadmap** tailored to your weekly study hours.\n"
                "3. Add a Gemini API key in `backend/.env` to unlock live conversational AI coaching."
            ),
            "ai_configured": False,
            "ai_source": "unconfigured",
        }

    prompt = (
        f"You are SkillWise AI Career Assistant. User profile context (anonymized): {json.dumps(safe_context)}. "
        f"Recent conversation: {json.dumps(history[-4:])}. "
        f"User question: {message}. "
        f"Reply concisely (under 180 words) with clear, actionable advice in plain text. "
        f"Do NOT use asterisks (* or **), markdown headings (#), or markdown link syntax like [name](url)."
    )

    try:
        raw_reply = await _call_gemini_raw(prompt, json_mode=False, max_output_tokens=400)
        if raw_reply and raw_reply.strip():
            return {
                "reply": _clean_chat_text(raw_reply),
                "ai_configured": True,
                "ai_source": "gemini-api",
            }
    except Exception as exc:
        logger.warning("AI chat call failed: %r", exc)

    return {
        "reply": "The AI provider could not be reached right now. Please verify your API key and quota in `backend/.env` and try again.",
        "ai_configured": True,
        "ai_source": "error",
    }
