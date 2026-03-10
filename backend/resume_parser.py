"""
ResuMatch — Resume Parser Module
Extracts structured information from resume text using NLP techniques.
"""

import re
from typing import Dict, List, Optional


# Comprehensive skills database for extraction
SKILLS_DATABASE = {
    # Programming Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "c", "ruby", "go", "golang",
    "rust", "swift", "kotlin", "php", "scala", "r", "matlab", "perl", "dart", "lua",
    "objective-c", "shell", "bash", "powershell", "sql", "nosql", "graphql",
    # Web Technologies
    "html", "css", "sass", "less", "bootstrap", "tailwind", "react", "reactjs", "react.js",
    "angular", "angularjs", "vue", "vuejs", "vue.js", "svelte", "next.js", "nextjs",
    "nuxt.js", "gatsby", "webpack", "vite", "babel", "jquery", "node.js", "nodejs",
    "express", "express.js", "fastapi", "flask", "django", "spring", "spring boot",
    "asp.net", ".net", "laravel", "rails", "ruby on rails",
    # Data Science & ML
    "machine learning", "deep learning", "artificial intelligence", "ai", "ml",
    "natural language processing", "nlp", "computer vision", "tensorflow", "pytorch",
    "keras", "scikit-learn", "sklearn", "pandas", "numpy", "scipy", "matplotlib",
    "seaborn", "plotly", "tableau", "power bi", "data analysis", "data science",
    "data engineering", "data visualization", "statistics", "big data",
    "neural networks", "transformers", "bert", "gpt", "llm", "generative ai",
    # Cloud & DevOps
    "aws", "amazon web services", "azure", "google cloud", "gcp", "docker",
    "kubernetes", "k8s", "terraform", "ansible", "jenkins", "ci/cd", "github actions",
    "gitlab ci", "circleci", "heroku", "vercel", "netlify", "cloudflare",
    "linux", "unix", "nginx", "apache",
    # Databases
    "mysql", "postgresql", "postgres", "mongodb", "redis", "elasticsearch",
    "cassandra", "dynamodb", "firebase", "supabase", "sqlite", "oracle",
    "sql server", "mariadb", "neo4j", "couchdb",
    # Tools & Platforms
    "git", "github", "gitlab", "bitbucket", "jira", "confluence", "slack",
    "figma", "sketch", "adobe xd", "photoshop", "illustrator",
    "postman", "swagger", "rest api", "restful", "microservices", "api",
    # Methodologies
    "agile", "scrum", "kanban", "waterfall", "devops", "tdd", "bdd",
    "design patterns", "solid", "oop", "functional programming",
    # Security
    "cybersecurity", "penetration testing", "encryption", "oauth", "jwt",
    "ssl", "tls", "firewall", "siem", "soc",
    # Mobile
    "android", "ios", "react native", "flutter", "xamarin", "ionic",
    "mobile development", "responsive design",
    # Other
    "blockchain", "ethereum", "solidity", "web3",
    "iot", "internet of things", "embedded systems",
    "project management", "leadership", "communication",
    "problem solving", "critical thinking", "teamwork",
}

# Education keywords
EDUCATION_KEYWORDS = [
    "education", "academic", "qualification", "university", "college",
    "school", "degree", "bachelor", "master", "phd", "doctorate",
    "diploma", "certificate", "b.tech", "b.e", "b.sc", "b.a",
    "m.tech", "m.e", "m.sc", "m.a", "mba", "b.com", "m.com",
]

# Experience keywords
EXPERIENCE_KEYWORDS = [
    "experience", "work history", "employment", "professional experience",
    "work experience", "career", "job history", "positions held",
]

# Certification keywords
CERTIFICATION_KEYWORDS = [
    "certification", "certifications", "certified", "certificate",
    "licenses", "accreditation", "professional development",
]

# Project keywords
PROJECT_KEYWORDS = [
    "project", "projects", "personal projects", "academic projects",
    "key projects", "notable projects", "portfolio",
]

# Common degree patterns
DEGREE_PATTERNS = [
    r"(?:bachelor|master|phd|doctorate|diploma|associate)(?:'s)?[\s]+(?:of|in)\s+[\w\s]+",
    r"(?:b\.?(?:tech|e|sc|a|com|s)|m\.?(?:tech|e|sc|a|com|s|ba)|ph\.?d|mba)[\s.,]",
    r"(?:bachelor|master|doctor)\s+of\s+\w+",
]


def extract_email(text: str) -> Optional[str]:
    """Extract email address from text."""
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(pattern, text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    """Extract phone number from text."""
    patterns = [
        r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
        r'(?:\+?\d{1,3}[-.\s]?)?\d{10}',
        r'(?:\+?\d{1,3}[-.\s]?)?\d{5}[-.\s]?\d{5}',
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0).strip()
    return None


def extract_name(text: str) -> str:
    """Extract candidate name (typically the first line of a resume)."""
    lines = text.strip().split('\n')
    for line in lines[:5]:
        line = line.strip()
        if not line:
            continue
        # Skip lines that look like headers or contact info
        if re.search(r'@|http|www\.|phone|email|address|resume|curriculum|cv', line, re.IGNORECASE):
            continue
        # A name is typically 2-4 words, all starting with capital letters
        words = line.split()
        if 1 <= len(words) <= 5:
            if all(w[0].isupper() for w in words if w.isalpha()):
                return line
    return "Unknown"


def extract_skills(text: str) -> List[str]:
    """Extract skills from resume text using keyword matching."""
    text_lower = text.lower()
    found_skills = set()

    for skill in SKILLS_DATABASE:
        # Use word boundary matching for short skills
        if len(skill) <= 3:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill.upper() if len(skill) <= 3 else skill.title())
        else:
            if skill in text_lower:
                found_skills.add(skill.title())

    return sorted(list(found_skills))


def extract_section(text: str, keywords: List[str]) -> str:
    """Extract a section from resume text based on section header keywords."""
    lines = text.split('\n')
    section_content = []
    capturing = False
    section_headers = [
        "education", "experience", "skills", "projects", "certifications",
        "summary", "objective", "profile", "achievements", "awards",
        "publications", "references", "interests", "hobbies",
        "work history", "employment", "professional", "technical",
        "academic", "qualification", "certificate", "portfolio",
    ]

    for i, line in enumerate(lines):
        line_lower = line.strip().lower()

        if any(kw in line_lower for kw in keywords):
            capturing = True
            continue

        if capturing:
            # Stop if we hit another section header
            if any(header in line_lower for header in section_headers) and len(line.strip()) < 60:
                break
            if line.strip():
                section_content.append(line.strip())

    return '\n'.join(section_content)


def extract_education(text: str) -> List[str]:
    """Extract education details."""
    section = extract_section(text, EDUCATION_KEYWORDS)
    if section:
        entries = [e.strip() for e in section.split('\n') if e.strip() and len(e.strip()) > 5]
        return entries[:10]

    # Fallback: look for degree patterns
    education = []
    for pattern in DEGREE_PATTERNS:
        matches = re.findall(pattern, text, re.IGNORECASE)
        education.extend([m.strip() for m in matches])
    return list(set(education))[:10]


def extract_experience(text: str) -> List[str]:
    """Extract work experience details."""
    section = extract_section(text, EXPERIENCE_KEYWORDS)
    if section:
        entries = [e.strip() for e in section.split('\n') if e.strip() and len(e.strip()) > 5]
        return entries[:20]
    return []


def extract_certifications(text: str) -> List[str]:
    """Extract certifications."""
    section = extract_section(text, CERTIFICATION_KEYWORDS)
    if section:
        entries = [e.strip() for e in section.split('\n') if e.strip() and len(e.strip()) > 5]
        return entries[:10]
    return []


def extract_projects(text: str) -> List[str]:
    """Extract project details."""
    section = extract_section(text, PROJECT_KEYWORDS)
    if section:
        entries = [e.strip() for e in section.split('\n') if e.strip() and len(e.strip()) > 5]
        return entries[:15]
    return []


def calculate_years_of_experience(text: str) -> float:
    """Estimate years of experience from resume text."""
    # Look for explicit mention
    patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)[\s]+(?:of\s+)?experience',
        r'experience[\s:]+(\d+)\+?\s*(?:years?|yrs?)',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return float(match.group(1))

    # Count year ranges in experience section
    year_pattern = r'(20\d{2}|19\d{2})\s*[-–—to]+\s*(20\d{2}|19\d{2}|present|current)'
    matches = re.findall(year_pattern, text, re.IGNORECASE)
    if matches:
        total_years = 0
        for start, end in matches:
            start_year = int(start)
            end_year = 2026 if end.lower() in ('present', 'current') else int(end)
            total_years += max(0, end_year - start_year)
        return float(total_years)

    return 0.0


def parse_resume(text: str) -> Dict:
    """Parse resume text and extract all structured information."""
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience": extract_experience(text),
        "certifications": extract_certifications(text),
        "projects": extract_projects(text),
        "years_of_experience": calculate_years_of_experience(text),
        "raw_text": text[:5000],  # Truncate for storage
    }
