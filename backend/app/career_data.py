"""Occupational skill benchmarks and documented weighted skill-matching methodology.

Methodology (Weighted Skill-Matching Formula):
- Each required skill for a target occupation is assigned an importance tier:
    * High   -> weight = 3.0, target proficiency = 85
    * Medium -> weight = 2.0, target proficiency = 75
    * Low    -> weight = 1.0, target proficiency = 65
- For each required skill i, the candidate's current proficiency P_user (0..100) is matched
  (case-insensitive, including programming languages) and compared to P_req:
    * ratio_i = min(P_user / P_req, 1.0)
- Overall Readiness Score = 100 * sum(weight_i * ratio_i) / sum(weight_i)
- Technical Score & Soft Skill Score are computed using the same weighted formula over their
  respective subsets.
- Skills are classified as:
    * Existing: P_user >= P_req
    * Needs Improvement: 0 < P_user < P_req
    * Missing: P_user == 0
"""

from typing import Any, Dict, List, Tuple

IMPORTANCE_WEIGHTS = {
    "High": 3.0,
    "Medium": 2.0,
    "Low": 1.0,
}

DEFAULT_TARGET_PROFICIENCY = {
    "High": 85,
    "Medium": 75,
    "Low": 65,
}

CAREER_CATALOG: List[Dict[str, Any]] = [
    {
        "slug": "full-stack-developer",
        "title": "Full Stack Developer",
        "domain": "Software Engineering",
        "esco_query": "software developer",
        "description": "Designs, builds, and maintains end-to-end web applications across responsive frontends, scalable backend APIs, and relational/NoSQL databases.",
        "salary_range": "$85,000 - $145,000",
        "demand_level": "Very High",
        "technical_skills": [
            {"name": "JavaScript", "importance": "High", "target": 85},
            {"name": "TypeScript", "importance": "High", "target": 80},
            {"name": "React", "importance": "High", "target": 85},
            {"name": "HTML & CSS", "importance": "High", "target": 85},
            {"name": "Node.js / Python APIs", "importance": "High", "target": 80},
            {"name": "SQL & Databases", "importance": "High", "target": 80},
            {"name": "REST & GraphQL APIs", "importance": "Medium", "target": 75},
            {"name": "Git & Version Control", "importance": "Medium", "target": 80},
            {"name": "Docker & CI/CD", "importance": "Low", "target": 65},
            {"name": "Automated Testing", "importance": "Medium", "target": 70},
        ],
        "soft_skills": [
            {"name": "Problem Solving", "importance": "High", "target": 85},
            {"name": "Communication", "importance": "Medium", "target": 75},
            {"name": "Agile Collaboration", "importance": "Medium", "target": 75},
            {"name": "Time Management", "importance": "Low", "target": 70},
        ],
        "tools": ["VS Code", "GitHub", "PostgreSQL", "Docker", "Postman", "Tailwind CSS"],
        "progression": [
            "Junior Full Stack Developer",
            "Mid-Level Full Stack Engineer",
            "Senior Full Stack Engineer",
            "Staff / Principal Architect",
        ],
    },
    {
        "slug": "data-scientist",
        "title": "Data Scientist",
        "domain": "Data & AI",
        "esco_query": "data scientist",
        "description": "Extracts actionable insights from complex datasets using statistical modeling, machine learning, experimentation, and data storytelling.",
        "salary_range": "$95,000 - $160,000",
        "demand_level": "High",
        "technical_skills": [
            {"name": "Python", "importance": "High", "target": 88},
            {"name": "Statistics & Probability", "importance": "High", "target": 85},
            {"name": "Machine Learning", "importance": "High", "target": 85},
            {"name": "SQL", "importance": "High", "target": 80},
            {"name": "Pandas & NumPy", "importance": "High", "target": 85},
            {"name": "Data Visualization", "importance": "Medium", "target": 75},
            {"name": "Scikit-learn", "importance": "Medium", "target": 80},
            {"name": "Deep Learning Basics", "importance": "Low", "target": 65},
            {"name": "A/B Testing", "importance": "Medium", "target": 75},
        ],
        "soft_skills": [
            {"name": "Analytical Thinking", "importance": "High", "target": 85},
            {"name": "Data Storytelling", "importance": "High", "target": 80},
            {"name": "Business Acumen", "importance": "Medium", "target": 75},
            {"name": "Communication", "importance": "Medium", "target": 75},
        ],
        "tools": ["JupyterLab", "scikit-learn", "PyTorch", "Tableau", "PostgreSQL", "Git"],
        "progression": [
            "Junior Data Scientist",
            "Data Scientist",
            "Senior Data Scientist",
            "Lead / Head of Data Science",
        ],
    },
    {
        "slug": "ai-ml-engineer",
        "title": "AI/ML Engineer",
        "domain": "Data & AI",
        "esco_query": "machine learning engineer",
        "description": "Architects, trains, fine-tunes, and deploys production machine learning models, LLM applications, and scalable inference pipelines.",
        "salary_range": "$110,000 - $185,000",
        "demand_level": "Very High",
        "technical_skills": [
            {"name": "Python", "importance": "High", "target": 90},
            {"name": "PyTorch / TensorFlow", "importance": "High", "target": 85},
            {"name": "Machine Learning", "importance": "High", "target": 85},
            {"name": "Deep Learning & Transformers", "importance": "High", "target": 80},
            {"name": "LLM & Prompt Engineering", "importance": "Medium", "target": 75},
            {"name": "MLOps & Model Deployment", "importance": "High", "target": 80},
            {"name": "Docker & Kubernetes", "importance": "Medium", "target": 75},
            {"name": "Linear Algebra & Calculus", "importance": "Medium", "target": 75},
            {"name": "FastAPI / Model Serving", "importance": "Low", "target": 70},
        ],
        "soft_skills": [
            {"name": "Research Mindset", "importance": "High", "target": 85},
            {"name": "Problem Solving", "importance": "High", "target": 85},
            {"name": "Cross-functional Collaboration", "importance": "Medium", "target": 75},
        ],
        "tools": ["PyTorch", "Hugging Face", "MLflow", "Docker", "FastAPI", "Weights & Biases"],
        "progression": [
            "Junior ML Engineer",
            "AI/ML Engineer",
            "Senior ML Systems Engineer",
            "Principal AI Architect",
        ],
    },
    {
        "slug": "cybersecurity-analyst",
        "title": "Cybersecurity Analyst",
        "domain": "Security",
        "esco_query": "information security analyst",
        "description": "Protects organizational networks, systems, and data by monitoring threats, conducting vulnerability assessments, and responding to incidents.",
        "salary_range": "$80,000 - $138,000",
        "demand_level": "Very High",
        "technical_skills": [
            {"name": "Network Security", "importance": "High", "target": 85},
            {"name": "SIEM & Log Analysis", "importance": "High", "target": 80},
            {"name": "Linux Administration", "importance": "High", "target": 80},
            {"name": "Vulnerability Assessment", "importance": "High", "target": 80},
            {"name": "Incident Response", "importance": "High", "target": 80},
            {"name": "Python / Bash Scripting", "importance": "Medium", "target": 75},
            {"name": "Cloud Security", "importance": "Medium", "target": 75},
            {"name": "Cryptography Basics", "importance": "Low", "target": 65},
        ],
        "soft_skills": [
            {"name": "Attention to Detail", "importance": "High", "target": 88},
            {"name": "Critical Thinking", "importance": "High", "target": 85},
            {"name": "Crisis Communication", "importance": "Medium", "target": 75},
        ],
        "tools": ["Wireshark", "Splunk", "Nmap", "Burp Suite", "Metasploit", "CrowdStrike"],
        "progression": [
            "SOC Analyst Tier 1",
            "Cybersecurity Analyst Tier 2",
            "Senior Security Engineer",
            "CISO / Security Architect",
        ],
    },
    {
        "slug": "cloud-engineer",
        "title": "Cloud Engineer",
        "domain": "Cloud & Infrastructure",
        "esco_query": "cloud engineer",
        "description": "Designs, provisions, and optimizes resilient cloud infrastructure across AWS, Azure, or GCP using Infrastructure as Code and automation.",
        "salary_range": "$95,000 - $155,000",
        "demand_level": "High",
        "technical_skills": [
            {"name": "AWS / Azure / GCP", "importance": "High", "target": 85},
            {"name": "Linux & Networking", "importance": "High", "target": 85},
            {"name": "Terraform / IaC", "importance": "High", "target": 80},
            {"name": "Docker & Containers", "importance": "High", "target": 80},
            {"name": "Kubernetes", "importance": "Medium", "target": 75},
            {"name": "IAM & Cloud Security", "importance": "High", "target": 80},
            {"name": "Python / Bash", "importance": "Medium", "target": 75},
            {"name": "Monitoring & Observability", "importance": "Low", "target": 70},
        ],
        "soft_skills": [
            {"name": "Systems Thinking", "importance": "High", "target": 85},
            {"name": "Documentation", "importance": "Medium", "target": 75},
            {"name": "Collaboration", "importance": "Medium", "target": 75},
        ],
        "tools": ["AWS", "Terraform", "Kubernetes", "Docker", "Prometheus", "GitHub Actions"],
        "progression": [
            "Junior Cloud Associate",
            "Cloud Engineer",
            "Senior Cloud Architect",
            "Principal Infrastructure Lead",
        ],
    },
    {
        "slug": "data-analyst",
        "title": "Data Analyst",
        "domain": "Data & AI",
        "esco_query": "data analyst",
        "description": "Transforms raw business data into clear dashboards, KPI reports, and strategic recommendations for product and executive teams.",
        "salary_range": "$68,000 - $112,000",
        "demand_level": "High",
        "technical_skills": [
            {"name": "SQL", "importance": "High", "target": 85},
            {"name": "Excel / Spreadsheets", "importance": "High", "target": 85},
            {"name": "Data Visualization (Power BI / Tableau)", "importance": "High", "target": 80},
            {"name": "Python / R", "importance": "Medium", "target": 75},
            {"name": "Statistics", "importance": "Medium", "target": 75},
            {"name": "Data Cleaning & ETL", "importance": "High", "target": 80},
            {"name": "Reporting & Dashboards", "importance": "Low", "target": 70},
        ],
        "soft_skills": [
            {"name": "Business Acumen", "importance": "High", "target": 80},
            {"name": "Communication", "importance": "High", "target": 85},
            {"name": "Attention to Detail", "importance": "Medium", "target": 80},
        ],
        "tools": ["SQL", "Power BI", "Tableau", "Excel", "Python", "Google BigQuery"],
        "progression": [
            "Junior Data Analyst",
            "Data Analyst",
            "Senior Analytics Engineer",
            "Analytics Manager",
        ],
    },
    {
        "slug": "ui-ux-designer",
        "title": "UI/UX Designer",
        "domain": "Design & Product",
        "esco_query": "user interface designer",
        "description": "Crafts intuitive, accessible, and visually compelling digital experiences through user research, wireframing, prototyping, and design systems.",
        "salary_range": "$75,000 - $130,000",
        "demand_level": "High",
        "technical_skills": [
            {"name": "Figma", "importance": "High", "target": 88},
            {"name": "Wireframing & Prototyping", "importance": "High", "target": 85},
            {"name": "User Research & Usability Testing", "importance": "High", "target": 80},
            {"name": "Design Systems", "importance": "High", "target": 80},
            {"name": "Accessibility (WCAG)", "importance": "Medium", "target": 75},
            {"name": "Visual Typography & Color Theory", "importance": "High", "target": 85},
            {"name": "HTML & CSS Basics", "importance": "Low", "target": 65},
        ],
        "soft_skills": [
            {"name": "Empathy", "importance": "High", "target": 88},
            {"name": "Storytelling & Presentation", "importance": "High", "target": 80},
            {"name": "Collaboration with Engineers", "importance": "Medium", "target": 80},
        ],
        "tools": ["Figma", "FigJam", "Maze", "Adobe Creative Cloud", "Storybook", "Notion"],
        "progression": [
            "Junior Product Designer",
            "UI/UX Designer",
            "Senior Product Designer",
            "Design Director / Head of UX",
        ],
    },
    {
        "slug": "devops-engineer",
        "title": "DevOps Engineer",
        "domain": "Cloud & Infrastructure",
        "esco_query": "devops engineer",
        "description": "Bridges software development and operations by automating CI/CD pipelines, container orchestration, reliability monitoring, and release workflows.",
        "salary_range": "$100,000 - $160,000",
        "demand_level": "Very High",
        "technical_skills": [
            {"name": "CI/CD Pipelines", "importance": "High", "target": 85},
            {"name": "Docker & Kubernetes", "importance": "High", "target": 85},
            {"name": "Linux & Shell Scripting", "importance": "High", "target": 85},
            {"name": "Terraform / Ansible", "importance": "High", "target": 80},
            {"name": "Cloud Platforms (AWS/GCP/Azure)", "importance": "High", "target": 80},
            {"name": "Git & Branching Strategies", "importance": "Medium", "target": 80},
            {"name": "Observability (Prometheus/Grafana)", "importance": "Medium", "target": 75},
            {"name": "Python / Go", "importance": "Low", "target": 70},
        ],
        "soft_skills": [
            {"name": "Incident Management", "importance": "High", "target": 85},
            {"name": "Cross-team Collaboration", "importance": "High", "target": 80},
            {"name": "Automation Mindset", "importance": "Medium", "target": 80},
        ],
        "tools": ["GitHub Actions", "Jenkins", "Docker", "Kubernetes", "Terraform", "Grafana"],
        "progression": [
            "Junior DevOps Engineer",
            "DevOps / SRE Engineer",
            "Senior Platform Engineer",
            "VP of Infrastructure",
        ],
    },
    {
        "slug": "software-developer",
        "title": "Software Developer",
        "domain": "Software Engineering",
        "esco_query": "software developer",
        "description": "Designs, writes, tests, and maintains reliable software systems using clean architecture, data structures, and algorithms.",
        "salary_range": "$85,000 - $150,000",
        "demand_level": "Very High",
        "technical_skills": [
            {"name": "Data Structures & Algorithms", "importance": "High", "target": 85},
            {"name": "Python / Java / C++", "importance": "High", "target": 85},
            {"name": "Object-Oriented Design", "importance": "High", "target": 80},
            {"name": "SQL & Data Modeling", "importance": "Medium", "target": 75},
            {"name": "Git & Code Review", "importance": "High", "target": 80},
            {"name": "Unit & Integration Testing", "importance": "Medium", "target": 75},
            {"name": "System Design", "importance": "Medium", "target": 75},
            {"name": "API Integration", "importance": "Low", "target": 70},
        ],
        "soft_skills": [
            {"name": "Problem Solving", "importance": "High", "target": 85},
            {"name": "Communication", "importance": "Medium", "target": 75},
            {"name": "Adaptability", "importance": "Medium", "target": 75},
        ],
        "tools": ["Git", "VS Code / IntelliJ", "PostgreSQL", "Docker", "Jira", "pytest / JUnit"],
        "progression": [
            "Software Developer I",
            "Software Developer II",
            "Senior Software Engineer",
            "Principal Engineer",
        ],
    },
    {
        "slug": "business-analyst",
        "title": "Business Analyst",
        "domain": "Business & Product",
        "esco_query": "business analyst",
        "description": "Analyzes business processes, gathers stakeholder requirements, models workflows, and translates business needs into technical specifications.",
        "salary_range": "$72,000 - $120,000",
        "demand_level": "High",
        "technical_skills": [
            {"name": "Requirements Gathering & BRD", "importance": "High", "target": 85},
            {"name": "SQL & Data Querying", "importance": "High", "target": 75},
            {"name": "Excel & Financial Modeling", "importance": "High", "target": 85},
            {"name": "Process Modeling (BPMN/UML)", "importance": "Medium", "target": 75},
            {"name": "BI Dashboards (Tableau/Power BI)", "importance": "Medium", "target": 75},
            {"name": "Agile & User Stories", "importance": "High", "target": 80},
            {"name": "API & System Basics", "importance": "Low", "target": 65},
        ],
        "soft_skills": [
            {"name": "Stakeholder Management", "importance": "High", "target": 88},
            {"name": "Communication & Facilitation", "importance": "High", "target": 85},
            {"name": "Analytical Thinking", "importance": "High", "target": 85},
        ],
        "tools": ["Jira", "Confluence", "Excel", "SQL", "Power BI", "Lucidchart"],
        "progression": [
            "Junior Business Analyst",
            "Business Analyst",
            "Senior Business / Product Analyst",
            "Product Manager / Director",
        ],
    },
]


def get_career_by_title_or_slug(role_name: str) -> Dict[str, Any]:
    """Find the closest matching career benchmark by slug or title."""
    normalized = role_name.strip().lower()
    for career in CAREER_CATALOG:
        if career["slug"] == normalized or career["title"].lower() == normalized:
            return career
    for career in CAREER_CATALOG:
        if normalized in career["title"].lower() or career["title"].lower() in normalized:
            return career
    # Default fallback to Software Developer if custom role isn't in catalog
    return CAREER_CATALOG[0]


def _match_user_proficiency(
    skill_name: str,
    user_skill_map: Dict[str, int],
    programming_languages: List[str],
) -> int:
    """Match a required skill against the user's declared skills and languages."""
    target = skill_name.lower()
    # Exact match
    if target in user_skill_map:
        return user_skill_map[target]

    # Token / substring match (e.g., "Python / Java / C++" matches "python")
    tokens = [t.strip() for t in target.replace("/", " ").replace("&", " ").replace("(", " ").replace(")", " ").split() if len(t.strip()) > 1]
    best_match = 0
    for uname, prof in user_skill_map.items():
        if uname in target or target in uname:
            best_match = max(best_match, prof)
        elif any(tok == uname for tok in tokens):
            best_match = max(best_match, prof)

    # Check programming languages list (default 70 proficiency if listed without explicit score)
    for lang in programming_languages:
        l_norm = lang.strip().lower()
        if l_norm and (l_norm in target or target in l_norm or any(tok == l_norm for tok in tokens)):
            best_match = max(best_match, 70)

    return best_match


def calculate_weighted_skill_gap(
    desired_role: str,
    technical_skills: List[Dict[str, Any]],
    soft_skills: List[Dict[str, Any]],
    programming_languages: List[str],
    experience_level: str = "Beginner",
) -> Dict[str, Any]:
    """Compute deterministic, weighted skill-gap analysis."""
    career = get_career_by_title_or_slug(desired_role)

    user_tech_map = {s["name"].strip().lower(): int(s.get("proficiency", 50)) for s in technical_skills if s.get("name")}
    user_soft_map = {s["name"].strip().lower(): int(s.get("proficiency", 50)) for s in soft_skills if s.get("name")}
    combined_map = {**user_tech_map, **user_soft_map}

    # Slight experience modifier for partial credit only when user has relevant skills
    exp_bonus = {"Beginner": 0, "Intermediate": 5, "Advanced": 10}.get(experience_level, 0)

    existing_skills: List[Dict[str, Any]] = []
    missing_skills: List[Dict[str, Any]] = []
    improvement_skills: List[Dict[str, Any]] = []
    skill_comparison: List[Dict[str, Any]] = []

    def evaluate_group(req_list: List[Dict[str, Any]], category: str) -> Tuple[float, float]:
        weighted_sum = 0.0
        total_weight = 0.0
        for req in req_list:
            name = req["name"]
            importance = req.get("importance", "Medium")
            weight = IMPORTANCE_WEIGHTS.get(importance, 2.0)
            target_prof = req.get("target", DEFAULT_TARGET_PROFICIENCY.get(importance, 75))

            raw_prof = _match_user_proficiency(name, combined_map, programming_languages)
            current_prof = min(100, raw_prof + (exp_bonus if raw_prof > 0 else 0))

            ratio = min(current_prof / float(target_prof), 1.0) if target_prof > 0 else 1.0
            weighted_sum += weight * ratio
            total_weight += weight

            entry = {
                "name": name,
                "category": category,
                "importance": importance,
                "current_proficiency": current_prof,
                "required_proficiency": target_prof,
                "gap": max(0, target_prof - current_prof),
            }
            skill_comparison.append(entry)

            if current_prof >= target_prof:
                existing_skills.append(entry)
            elif current_prof == 0:
                missing_skills.append(entry)
            else:
                improvement_skills.append(entry)

        score = round((weighted_sum / total_weight) * 100, 1) if total_weight > 0 else 0.0
        return score, weighted_sum, total_weight

    tech_score, tech_w_sum, tech_w_total = evaluate_group(career["technical_skills"], "Technical")
    soft_score, soft_w_sum, soft_w_total = evaluate_group(career["soft_skills"], "Soft Skill")

    total_w = tech_w_total + soft_w_total
    overall_score = round(((tech_w_sum + soft_w_sum) / total_w) * 100, 1) if total_w > 0 else 0.0

    # Sort missing & improvement by importance priority
    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    missing_skills.sort(key=lambda x: priority_order.get(x["importance"], 3))
    improvement_skills.sort(key=lambda x: (priority_order.get(x["importance"], 3), -x["gap"]))

    methodology_notes = (
        f"Calculated using weighted skill matching against {career['title']} benchmarks: "
        f"High importance (weight 3.0, target 85%), Medium (weight 2.0, target 75%), "
        f"Low (weight 1.0, target 65%). Overall = {overall_score}% "
        f"(Technical: {tech_score}%, Soft Skills: {soft_score}%)."
    )

    return {
        "career": career,
        "readiness_score": overall_score,
        "technical_score": tech_score,
        "soft_skill_score": soft_score,
        "existing_skills": existing_skills,
        "missing_skills": missing_skills,
        "improvement_skills": improvement_skills,
        "skill_comparison": skill_comparison,
        "methodology_notes": methodology_notes,
    }
