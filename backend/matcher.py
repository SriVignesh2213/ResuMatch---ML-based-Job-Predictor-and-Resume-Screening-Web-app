"""
ResuMatch — AI Matching Engine
Uses TF-IDF + Cosine Similarity and keyword analysis for resume-job matching.
"""

import re
import math
from typing import Dict, List, Tuple
from collections import Counter


# --- Text Preprocessing ---

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but", "by",
    "can", "could", "did", "do", "does", "doing", "done", "for", "from",
    "get", "got", "had", "has", "have", "having", "he", "her", "here", "hers",
    "herself", "him", "himself", "his", "how", "i", "if", "in", "into", "is",
    "it", "its", "itself", "just", "know", "let", "like", "make", "may", "me",
    "might", "more", "most", "much", "must", "my", "myself", "no", "nor", "not",
    "now", "of", "off", "on", "once", "only", "or", "other", "our", "ours",
    "ourselves", "out", "over", "own", "said", "same", "she", "should", "so",
    "some", "such", "than", "that", "the", "their", "theirs", "them",
    "themselves", "then", "there", "these", "they", "this", "those", "through",
    "to", "too", "under", "until", "up", "us", "very", "was", "we", "were",
    "what", "when", "where", "which", "while", "who", "whom", "why", "will",
    "with", "would", "you", "your", "yours", "yourself", "yourselves",
    "also", "about", "above", "after", "again", "against", "all", "am",
    "any", "because", "before", "below", "between", "both", "down", "during",
    "each", "few", "further", "had", "has", "have", "having",
    "able", "across", "along", "already", "although", "among", "around",
    "shall", "since", "still", "such", "take", "though", "toward", "upon",
    "well", "within", "without", "yet",
    # Resume-specific stop words
    "resume", "curriculum", "vitae", "cv", "page", "phone", "email",
    "address", "date", "birth", "gender", "nationality",
    "responsible", "responsibilities", "ability", "excellent",
    "strong", "good", "work", "working", "worked", "company",
    "team", "role", "position", "job", "employment",
}


def preprocess_text(text: str) -> List[str]:
    """Tokenize and clean text for analysis."""
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s.#+]', ' ', text)
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOP_WORDS and len(t) > 1]
    return tokens


def compute_tf(tokens: List[str]) -> Dict[str, float]:
    """Compute term frequency."""
    tf = Counter(tokens)
    total = len(tokens)
    return {word: count / total for word, count in tf.items()} if total > 0 else {}


def compute_idf(documents: List[List[str]]) -> Dict[str, float]:
    """Compute inverse document frequency."""
    n_docs = len(documents)
    idf = {}
    all_words = set(word for doc in documents for word in doc)

    for word in all_words:
        doc_count = sum(1 for doc in documents if word in doc)
        idf[word] = math.log((n_docs + 1) / (doc_count + 1)) + 1

    return idf


def compute_tfidf(tokens: List[str], idf: Dict[str, float]) -> Dict[str, float]:
    """Compute TF-IDF vector for a document."""
    tf = compute_tf(tokens)
    return {word: tf_val * idf.get(word, 1.0) for word, tf_val in tf.items()}


def cosine_similarity(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
    """Compute cosine similarity between two sparse vectors."""
    all_keys = set(vec_a.keys()) | set(vec_b.keys())

    dot_product = sum(vec_a.get(k, 0) * vec_b.get(k, 0) for k in all_keys)
    magnitude_a = math.sqrt(sum(v ** 2 for v in vec_a.values()))
    magnitude_b = math.sqrt(sum(v ** 2 for v in vec_b.values()))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


# --- JD Parsing ---

def extract_jd_requirements(jd_text: str) -> Dict:
    """Extract structured requirements from a job description."""
    from resume_parser import SKILLS_DATABASE

    text_lower = jd_text.lower()
    required_skills = set()

    for skill in SKILLS_DATABASE:
        if len(skill) <= 3:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                required_skills.add(skill.upper() if len(skill) <= 3 else skill.title())
        else:
            if skill in text_lower:
                required_skills.add(skill.title())

    # Extract experience requirement
    exp_pattern = r'(\d+)\+?\s*(?:years?|yrs?)[\s]+(?:of\s+)?(?:experience|exp)'
    exp_match = re.search(exp_pattern, text_lower)
    required_experience = float(exp_match.group(1)) if exp_match else 0

    # Extract education requirement
    education_keywords = ["bachelor", "master", "phd", "degree", "b.tech", "m.tech", "mba"]
    required_education = [kw for kw in education_keywords if kw in text_lower]

    return {
        "required_skills": sorted(list(required_skills)),
        "required_experience_years": required_experience,
        "required_education": required_education,
        "raw_text": jd_text,
    }


# --- Matching Engine ---

def calculate_skill_match(resume_skills: List[str], jd_skills: List[str]) -> Tuple[float, List[str], List[str]]:
    """Calculate skill-based match score."""
    if not jd_skills:
        return 100.0, resume_skills, []

    resume_set = set(s.lower() for s in resume_skills)
    jd_set = set(s.lower() for s in jd_skills)

    matched = resume_set & jd_set
    missing = jd_set - resume_set
    extra = resume_set - jd_set

    score = (len(matched) / len(jd_set)) * 100 if jd_set else 100

    matched_skills = sorted([s.title() for s in matched])
    missing_skills = sorted([s.title() for s in missing])

    return round(score, 1), matched_skills, missing_skills


def calculate_semantic_match(resume_text: str, jd_text: str) -> float:
    """Calculate semantic similarity using TF-IDF + Cosine Similarity."""
    resume_tokens = preprocess_text(resume_text)
    jd_tokens = preprocess_text(jd_text)

    if not resume_tokens or not jd_tokens:
        return 0.0

    documents = [resume_tokens, jd_tokens]
    idf = compute_idf(documents)

    resume_tfidf = compute_tfidf(resume_tokens, idf)
    jd_tfidf = compute_tfidf(jd_tokens, idf)

    similarity = cosine_similarity(resume_tfidf, jd_tfidf)
    return round(similarity * 100, 1)


def calculate_ats_score(resume_data: Dict, jd_data: Dict) -> Dict:
    """Calculate ATS compatibility score with detailed breakdown."""
    scores = {}

    # 1. Keyword Match (40% weight)
    skill_score, _, _ = calculate_skill_match(
        resume_data.get("skills", []),
        jd_data.get("required_skills", [])
    )
    scores["keyword_match"] = {"score": skill_score, "weight": 40}

    # 2. Semantic Relevance (30% weight)
    semantic_score = calculate_semantic_match(
        resume_data.get("raw_text", ""),
        jd_data.get("raw_text", "")
    )
    scores["semantic_relevance"] = {"score": semantic_score, "weight": 30}

    # 3. Experience Match (15% weight)
    required_exp = jd_data.get("required_experience_years", 0)
    actual_exp = resume_data.get("years_of_experience", 0)
    if required_exp == 0:
        exp_score = 80.0
    elif actual_exp >= required_exp:
        exp_score = 100.0
    else:
        exp_score = max(0, (actual_exp / required_exp) * 100)
    scores["experience_match"] = {"score": round(exp_score, 1), "weight": 15}

    # 4. Education Match (10% weight)
    resume_edu = ' '.join(resume_data.get("education", [])).lower()
    required_edu = jd_data.get("required_education", [])
    if not required_edu:
        edu_score = 80.0
    else:
        matched_edu = sum(1 for ed in required_edu if ed in resume_edu)
        edu_score = (matched_edu / len(required_edu)) * 100
    scores["education_match"] = {"score": round(edu_score, 1), "weight": 10}

    # 5. Format & Completeness (5% weight)
    completeness = 0
    if resume_data.get("name") and resume_data["name"] != "Unknown":
        completeness += 20
    if resume_data.get("email"):
        completeness += 20
    if resume_data.get("skills"):
        completeness += 20
    if resume_data.get("education"):
        completeness += 20
    if resume_data.get("experience"):
        completeness += 20
    scores["format_completeness"] = {"score": float(completeness), "weight": 5}

    # Overall ATS Score
    total_score = sum(
        s["score"] * s["weight"] / 100 for s in scores.values()
    )
    scores["overall"] = round(total_score, 1)

    return scores


def generate_suggestions(resume_data: Dict, jd_data: Dict, missing_skills: List[str]) -> List[Dict]:
    """Generate AI-powered improvement suggestions."""
    suggestions = []

    # Missing Skills Suggestions
    if missing_skills:
        top_missing = missing_skills[:8]
        suggestions.append({
            "category": "Missing Skills",
            "priority": "high",
            "icon": "🔴",
            "title": f"Add {len(top_missing)} Missing Key Skills",
            "description": f"Your resume is missing these important skills mentioned in the job description: {', '.join(top_missing)}. Consider adding relevant experience or projects that demonstrate these competencies.",
            "skills": top_missing,
        })

    # Experience Suggestions
    required_exp = jd_data.get("required_experience_years", 0)
    actual_exp = resume_data.get("years_of_experience", 0)
    if required_exp > 0 and actual_exp < required_exp:
        suggestions.append({
            "category": "Experience",
            "priority": "high",
            "icon": "📊",
            "title": "Highlight More Experience",
            "description": f"The job requires {required_exp}+ years of experience, but your resume shows approximately {actual_exp} years. Consider including freelance work, internships, or relevant volunteer experience to bridge the gap.",
        })

    # ATS Optimization
    suggestions.append({
        "category": "ATS Optimization",
        "priority": "medium",
        "icon": "🤖",
        "title": "Optimize for ATS Systems",
        "description": "Use standard section headings like 'Work Experience', 'Education', 'Skills', and 'Projects'. Avoid tables, graphics, and complex formatting that ATS systems may not parse correctly.",
    })

    # Keyword Density
    if missing_skills:
        suggestions.append({
            "category": "Keywords",
            "priority": "medium",
            "icon": "🔑",
            "title": "Increase Keyword Density",
            "description": "Naturally incorporate job-specific keywords throughout your resume — especially in your summary, experience descriptions, and skills section. Mirror the exact phrasing used in the job description where possible.",
        })

    # Project Enhancement
    if not resume_data.get("projects"):
        suggestions.append({
            "category": "Projects",
            "priority": "medium",
            "icon": "💡",
            "title": "Add a Projects Section",
            "description": "Include 2-3 relevant projects that demonstrate your skills. For each project, describe the problem, your approach, technologies used, and measurable outcomes.",
        })

    # Certifications
    if not resume_data.get("certifications"):
        suggestions.append({
            "category": "Certifications",
            "priority": "low",
            "icon": "🏆",
            "title": "Consider Adding Certifications",
            "description": "Industry certifications can significantly boost your resume's credibility. Look for relevant certifications that align with the job requirements.",
        })

    # Quantifiable Achievements
    suggestions.append({
        "category": "Impact",
        "priority": "medium",
        "icon": "📈",
        "title": "Use Quantifiable Achievements",
        "description": "Replace vague descriptions with measurable achievements. Instead of 'Improved performance', say 'Improved application performance by 40%, reducing load time from 3s to 1.8s'.",
    })

    return suggestions


def analyze_match(resume_text: str, jd_text: str) -> Dict:
    """Complete analysis pipeline — the main entry point."""
    from resume_parser import parse_resume

    # Parse resume
    resume_data = parse_resume(resume_text)

    # Parse JD
    jd_data = extract_jd_requirements(jd_text)

    # Skill matching
    skill_score, matched_skills, missing_skills = calculate_skill_match(
        resume_data["skills"],
        jd_data["required_skills"]
    )

    # Semantic matching
    semantic_score = calculate_semantic_match(resume_text, jd_text)

    # Overall match score (weighted combination)
    overall_score = round(skill_score * 0.5 + semantic_score * 0.5, 1)

    # ATS Score
    ats_scores = calculate_ats_score(resume_data, jd_data)

    # Suggestions
    suggestions = generate_suggestions(resume_data, jd_data, missing_skills)

    # Keyword analysis
    jd_tokens = preprocess_text(jd_text)
    resume_tokens = preprocess_text(resume_text)
    jd_keyword_freq = Counter(jd_tokens).most_common(20)
    keyword_optimization = []
    for word, count in jd_keyword_freq:
        resume_count = resume_tokens.count(word)
        keyword_optimization.append({
            "keyword": word,
            "jd_frequency": count,
            "resume_frequency": resume_count,
            "status": "present" if resume_count > 0 else "missing",
        })

    return {
        "overall_match_score": overall_score,
        "skill_match_score": skill_score,
        "semantic_match_score": semantic_score,
        "ats_score": ats_scores,
        "resume_data": {
            "name": resume_data["name"],
            "email": resume_data["email"],
            "phone": resume_data["phone"],
            "skills": resume_data["skills"],
            "education": resume_data["education"],
            "experience": resume_data["experience"],
            "certifications": resume_data["certifications"],
            "projects": resume_data["projects"],
            "years_of_experience": resume_data["years_of_experience"],
        },
        "jd_data": {
            "required_skills": jd_data["required_skills"],
            "required_experience_years": jd_data["required_experience_years"],
            "required_education": jd_data["required_education"],
        },
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "suggestions": suggestions,
        "keyword_optimization": keyword_optimization,
    }
