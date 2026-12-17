"""Learning Resources integration: GitHub REST API and keyless YouTube feeds."""

import asyncio
import re
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Set, Tuple
import httpx
from sqlalchemy.orm import Session

from ..career_data import CAREER_CATALOG
from ..config import get_settings
from .cache_service import get_cached_response, set_cached_response

settings = get_settings()

# Verified educational tech/CS YouTube channels & playlists for keyless live lookup
EDUCATIONAL_CHANNELS: List[Tuple[str, str, Tuple[str, ...]]] = [
    ("UC8butISFwT-Wl7EV0hUK0BQ", "freeCodeCamp.org", ("full stack", "web", "python", "data", "machine learning", "ai", "sql", "react", "javascript", "backend", "frontend", "cybersecurity", "android")),
    ("UC29ju8bIPH5as8OGnQzwJyA", "Traversy Media", ("full stack", "web", "react", "node", "javascript", "typescript", "html", "css", "frontend", "backend", "api", "express")),
    ("UCsBjURrPoezykLs9EqgamOA", "Fireship", ("full stack", "web", "react", "ai", "docker", "cloud", "javascript", "typescript", "system design")),
    ("UCW5YeuERMmlnqo4oq8vwUpg", "Net Ninja", ("full stack", "react", "node", "javascript", "typescript", "tailwind", "nextjs", "frontend", "ci/cd")),
    ("UCWv7vMbMWH4-V0ZXdmDpPBA", "Programming with Mosh", ("python", "javascript", "react", "sql", "java", "full stack", "backend", "ai")),
    ("UCCezIgC97PvUuR4_gbFUs5g", "Corey Schafer", ("python", "sql", "django", "flask", "git", "data", "pandas", "matplotlib")),
    ("UCtYLUTtgS3k1Fg4y5tAhLbw", "StatQuest with Josh Starmer", ("data", "machine learning", "statistics", "ai", "deep learning", "math", "python")),
    ("UCdngmbVKX1Tgre699-XLlUA", "TechWorld with Nana", ("devops", "docker", "kubernetes", "cloud", "aws", "ci/cd", "linux", "terraform")),
    ("UC9x0AN7BWHpCDHSm9NiJFJQ", "NetworkChuck", ("cybersecurity", "networking", "linux", "docker", "cloud", "security", "python")),
    ("UC_mYaQAE6-71rjSN6CeCA-g", "NeetCode", ("algorithms", "data structures", "interview", "system design", "python", "coding")),
]

EDUCATIONAL_PLAYLISTS: List[Tuple[str, Tuple[str, ...]]] = [
    ("PLWKjhJtqVAblQe2CCWqV4Zy3LY01Z8aF1", ("data", "data science", "python", "pandas", "numpy", "machine learning")),
    ("PLy7NrYWoggjwPggqtFsI_zMAwvG0SqYCb", ("docker", "kubernetes", "devops", "cloud", "containers")),
    ("PL-osiE80TeTskrapNbzXhwoFUiLCjGgY7", ("python", "programming", "backend", "data")),
]

# Verified YouTube video courses resolved live via YouTube oEmbed
VERIFIED_TOPIC_VIDEOS: List[Tuple[str, Tuple[str, ...]]] = [
    ("w7ejDZ8SWv8", ("react", "frontend", "full stack", "javascript", "web")),
    ("fBNz5xF-Kx4", ("node", "nodejs", "backend", "full stack", "javascript", "api")),
    ("L72fhGm1tfE", ("express", "node", "nodejs", "backend", "full stack", "api", "rest")),
    ("NNS4a9_nY44", ("typescript", "javascript", "frontend", "full stack", "web")),
    ("hdI2bqOjy3c", ("javascript", "frontend", "full stack", "web")),
    ("UB1O30fR-EE", ("html", "frontend", "full stack", "web")),
    ("yfoY53QXEnI", ("css", "frontend", "full stack", "web")),
    ("bMknfKXIFA8", ("react", "frontend", "full stack", "javascript")),
    ("HXV3zeQKqGY", ("sql", "database", "databases", "backend", "full stack", "data")),
    ("RGOj5yH7evk", ("git", "github", "version control", "full stack", "devops")),
    ("rfscVS0vtbw", ("python", "backend", "data", "machine learning", "programming")),
    ("i_LwzRVP7bg", ("machine learning", "ai", "data science", "python", "scikit-learn")),
    ("3c-iBn73dDE", ("docker", "devops", "cloud", "containers", "backend")),
    ("X48VuDVv0do", ("kubernetes", "devops", "cloud", "containers")),
    ("fis26HvvDII", ("android", "mobile", "kotlin", "java")),
]

_STOPWORDS: Set[str] = {
    "developer", "engineer", "scientist", "analyst", "architect", "specialist",
    "full", "course", "tutorial", "beginners", "beginner", "guide", "learn",
    "for", "and", "with", "the", "from", "into", "stack", "level",
    "version", "control", "basics", "automated",
}

_ATOM_NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}


async def fetch_github_repositories(db: Session, query: str) -> Dict[str, Any]:
    """Search GitHub REST API for high-quality open-source learning repositories."""
    cache_key = f"github:repos:{query.strip().lower()}"
    cached = get_cached_response(db, cache_key)
    if cached is not None:
        return cached

    headers = {"Accept": "application/vnd.github+json"}
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"

    params = {
        "q": f"{query} roadmap OR tutorial OR awesome OR starter",
        "sort": "stars",
        "order": "desc",
        "per_page": 6,
    }
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.get("https://api.github.com/search/repositories", headers=headers, params=params)
            resp.raise_for_status()
            data = resp.json()

        repos: List[Dict[str, Any]] = []
        for item in data.get("items", []):
            repos.append({
                "title": item.get("full_name", ""),
                "url": item.get("html_url", ""),
                "description": item.get("description") or "Open-source learning repository.",
                "stars": item.get("stargazers_count", 0),
                "language": item.get("language") or "Multiple",
                "source": "GitHub REST API",
            })

        payload = {"available": True, "source": "GitHub REST API", "items": repos}
        set_cached_response(db, cache_key, payload, ttl_hours=6)
        return payload
    except Exception as exc:
        return {
            "available": False,
            "source": "GitHub REST API",
            "error": f"GitHub API request failed: {type(exc).__name__}",
            "items": [],
        }


def _expand_query_terms(query: str) -> Tuple[List[str], List[str]]:
    """Return (phrases, skill_keywords) expanding known career titles into their required technical skills."""
    q_lower = query.strip().lower()
    phrases: List[str] = [q_lower] if q_lower else []
    keywords: List[str] = []

    for tok in re.findall(r"[a-z0-9+#.]+", q_lower):
        if len(tok) > 1 and tok not in _STOPWORDS:
            keywords.append(tok)

    for career in CAREER_CATALOG:
        title_l = career["title"].lower()
        if q_lower == title_l or (q_lower and (q_lower in title_l or title_l in q_lower)):
            for skill in career.get("technical_skills", []):
                skill_l = skill["name"].lower()
                for part in re.split(r"[/&,]+", skill_l):
                    cleaned = part.strip()
                    if cleaned and cleaned not in _STOPWORDS:
                        phrases.append(cleaned)
                        for tok in re.findall(r"[a-z0-9+#.]+", cleaned):
                            if len(tok) > 1 and tok not in _STOPWORDS:
                                keywords.append(tok)

    return list(dict.fromkeys(phrases)), list(dict.fromkeys(keywords))


async def _fetch_feed(
    client: httpx.AsyncClient,
    url: str,
    fallback_channel: str,
    tags: Tuple[str, ...],
) -> List[Dict[str, Any]]:
    resp = await client.get(url)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)
    channel_name = root.findtext("atom:title", fallback_channel, _ATOM_NS) or fallback_channel
    items: List[Dict[str, Any]] = []
    for entry in root.findall("atom:entry", _ATOM_NS):
        vid_id = entry.findtext("yt:videoId", "", _ATOM_NS).strip()
        title = entry.findtext("atom:title", "", _ATOM_NS).strip()
        if not vid_id or not title:
            continue
        group = entry.find("media:group", _ATOM_NS)
        description = ""
        thumbnail = f"https://i.ytimg.com/vi/{vid_id}/mqdefault.jpg"
        if group is not None:
            description = (group.findtext("media:description", "", _ATOM_NS) or "").strip()
            thumb_el = group.find("media:thumbnail", _ATOM_NS)
            if thumb_el is not None and thumb_el.attrib.get("url"):
                thumbnail = thumb_el.attrib["url"]
        items.append({
            "title": title,
            "url": f"https://www.youtube.com/watch?v={vid_id}",
            "description": description[:240],
            "channel": channel_name,
            "thumbnail": thumbnail,
            "source": "YouTube",
            "_tags": tags,
        })
    return items


async def _fetch_oembed_video(
    client: httpx.AsyncClient,
    vid_id: str,
    tags: Tuple[str, ...],
) -> Dict[str, Any]:
    watch_url = f"https://www.youtube.com/watch?v={vid_id}"
    resp = await client.get(
        "https://www.youtube.com/oembed",
        params={"url": watch_url, "format": "json"},
    )
    resp.raise_for_status()
    data = resp.json()
    return {
        "title": data.get("title", ""),
        "url": watch_url,
        "description": "",
        "channel": data.get("author_name", "YouTube"),
        "thumbnail": data.get("thumbnail_url") or f"https://i.ytimg.com/vi/{vid_id}/mqdefault.jpg",
        "source": "YouTube",
        "_tags": tags,
    }


def _score_video(item: Dict[str, Any], phrases: List[str], keywords: List[str]) -> int:
    title_l = item["title"].lower()
    desc_l = item["description"].lower()
    tags_tuple = item.get("_tags", ())
    tags_l = " ".join(tags_tuple).lower()

    score = 0
    for phrase in phrases:
        if phrase in title_l:
            score += 12
        elif phrase in tags_l:
            score += 6

    for kw in keywords:
        pattern = rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])"
        if re.search(pattern, title_l):
            score += 6
        elif re.search(pattern, tags_l):
            score += 3
        elif re.search(pattern, desc_l):
            score += 1
    return score


async def _fetch_youtube_rss_fallback(query: str) -> List[Dict[str, Any]]:
    """Fetch and strictly rank relevant YouTube tutorial videos without requiring an API key."""
    phrases, keywords = _expand_query_terms(query)
    if not phrases and not keywords:
        return []

    matching_videos = [
        (vid, tags)
        for vid, tags in VERIFIED_TOPIC_VIDEOS
        if any(p in " ".join(tags) or any(k in t for t in tags for k in keywords) for p in phrases)
    ]
    if not matching_videos:
        matching_videos = VERIFIED_TOPIC_VIDEOS[:8]

    matching_playlists = [
        (pid, tags)
        for pid, tags in EDUCATIONAL_PLAYLISTS
        if any(p in " ".join(tags) or any(k in t for t in tags for k in keywords) for p in phrases)
    ]

    matching_channels = [
        (cid, name, tags)
        for cid, name, tags in EDUCATIONAL_CHANNELS
        if any(p in " ".join(tags) or any(k in t for t in tags for k in keywords) for p in phrases)
    ]
    if not matching_channels:
        matching_channels = EDUCATIONAL_CHANNELS[:5]

    async with httpx.AsyncClient(timeout=8.0) as client:
        oembed_tasks = [_fetch_oembed_video(client, vid, tags) for vid, tags in matching_videos]
        playlist_tasks = [
            _fetch_feed(client, f"https://www.youtube.com/feeds/videos.xml?playlist_id={pid}", "YouTube", tags)
            for pid, tags in matching_playlists
        ]
        channel_tasks = [
            _fetch_feed(client, f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", name, ())
            for cid, name, tags in matching_channels
        ]
        results = await asyncio.gather(*oembed_tasks, *playlist_tasks, *channel_tasks, return_exceptions=True)

    seen_urls: Set[str] = set()
    scored: List[Tuple[int, int, Dict[str, Any]]] = []
    idx_counter = 0
    for res in results:
        if isinstance(res, Exception):
            continue
        batch = res if isinstance(res, list) else [res]
        for item in batch:
            url = item.get("url", "")
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            score = _score_video(item, phrases, keywords)
            item.pop("_tags", None)
            if score > 0:
                idx_counter += 1
                scored.append((score, -idx_counter, item))

    scored.sort(key=lambda pair: (pair[0], pair[1]), reverse=True)
    return [item for _, _, item in scored[:6]]


async def fetch_youtube_videos(db: Session, query: str) -> Dict[str, Any]:
    """Find educational YouTube tutorials from public YouTube feeds (no API key needed)."""
    cache_key = f"youtube:videos:public:v3:{query.strip().lower()}"
    cached = get_cached_response(db, cache_key)
    if cached is not None:
        return cached

    try:
        videos = await _fetch_youtube_rss_fallback(query)
    except Exception as exc:
        return {
            "configured": True,
            "source": "YouTube",
            "error": f"YouTube fetch failed: {type(exc).__name__}",
            "items": [],
        }
    payload = {"configured": True, "source": "YouTube", "items": videos}
    if videos:
        set_cached_response(db, cache_key, payload, ttl_hours=6)
    return payload
