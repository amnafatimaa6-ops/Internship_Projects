# ============================================================
# AI RESUME SKILL EXTRACTOR
# CENTRAL ANALYSIS & ELIGIBILITY PIPELINE
# VERSION 5.0
# ============================================================

import re

from src.skill_extractor import extract_skills
from src.entity_extractor import extract_entities
from src.skill_gap import (
    analyze_skill_gap,
    normalize_skill,
    flatten_skills,
    compare_skill_lists
)
from src.preprocessing import preprocess_text
from src.similarity import calculate_similarity


# ============================================================
# 1. GENERAL HELPERS
# ============================================================

def safe_dict(value):
    return value if isinstance(value, dict) else {}


def clean_list(values):
    """Clean a simple list of scalar values."""

    if values is None:
        return []

    if isinstance(values, str):
        values = [values]

    if not isinstance(values, (list, tuple, set)):
        return []

    results = []
    seen = set()

    for value in values:

        if value is None or isinstance(value, (dict, list, tuple, set)):
            continue

        cleaned = str(value).strip()

        if not cleaned:
            continue

        key = cleaned.casefold()

        if key not in seen:
            results.append(cleaned)
            seen.add(key)

    return results


def clean_skill_list(values):
    """
    Flatten skill dictionaries and nested lists into
    one unique list of skill names.
    """

    if values is None:
        return []

    if isinstance(values, str):
        values = [values]

    results = []
    seen = set()

    def add_value(value):

        if value is None:
            return

        if isinstance(value, dict):

            for nested_value in value.values():
                add_value(nested_value)

            return

        if isinstance(value, (list, tuple, set)):

            for nested_value in value:
                add_value(nested_value)

            return

        cleaned = str(value).strip()

        if not cleaned:
            return

        key = str(normalize_skill(cleaned) or cleaned).casefold()

        if key not in seen:
            results.append(cleaned)
            seen.add(key)

    add_value(values)

    return results


def flatten_skill_dictionary(skill_dictionary):
    return clean_skill_list(skill_dictionary)


def normalize_skill_dictionary(skill_dictionary):

    if not isinstance(skill_dictionary, dict):
        return {}

    normalized = {}

    for category, skills in skill_dictionary.items():

        cleaned = clean_skill_list(skills)

        if cleaned:
            normalized[str(category)] = cleaned

    return normalized


def split_sentences(text):

    return [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?])\s+|\n+",
            str(text or "")
        )
        if sentence.strip()
    ]


def unique_skills(values):
    return clean_skill_list(values)


# ============================================================
# 2. JOB SKILL CLASSIFICATION
# ============================================================

REQUIRED_PATTERNS = [
    r"\brequired\b",
    r"\bmandatory\b",
    r"\bmust have\b",
    r"\bmust possess\b",
    r"\bminimum requirement\b",
    r"\bessential\b",
    r"\bproficiency in\b",
    r"\bproficient in\b",
    r"\bstrong knowledge of\b",
    r"\bexperience with\b",
    r"\bexpertise in\b"
]

PREFERRED_PATTERNS = [
    r"\bpreferred\b",
    r"\bpreferably\b",
    r"\bdesired\b",
    r"\bnice to have\b",
    r"\bbonus\b",
    r"\badded advantage\b",
    r"\bgood to have\b",
    r"\bfamiliarity with\b"
]


def get_job_section(line):

    cleaned = re.sub(
        r"^[\s\-*•\d.)]+",
        "",
        str(line)
    ).strip().casefold()

    cleaned = re.sub(r"[:\s]+$", "", cleaned)

    required_headers = {
        "required skills",
        "requirements",
        "job requirements",
        "mandatory skills",
        "essential skills",
        "minimum qualifications",
        "technical requirements"
    }

    preferred_headers = {
        "preferred skills",
        "preferred qualifications",
        "desired skills",
        "nice to have",
        "bonus skills"
    }

    other_headers = {
        "responsibilities",
        "key responsibilities",
        "qualifications",
        "education",
        "about the role",
        "job description",
        "benefits",
        "what we offer",
        "experience",
        "preferred experience",
        "duties",
        "what you will do"
    }

    if cleaned in required_headers:
        return "required"

    if cleaned in preferred_headers:
        return "preferred"

    if cleaned in other_headers:
        return "other"

    return None


def classify_job_skills(job_description, job_skills):

    required = {}
    preferred = {}
    unspecified = {}

    lines = str(job_description or "").splitlines()

    sections = []
    current_section = None

    for line in lines:

        header = get_job_section(line)

        if header is not None:
            current_section = header

        sections.append((line, current_section))

    for category, skills in safe_dict(job_skills).items():

        required[category] = []
        preferred[category] = []
        unspecified[category] = []

        for skill in clean_skill_list(skills):

            pattern = re.compile(
                r"(?<!\w)"
                + re.escape(skill)
                + r"(?!\w)",
                re.IGNORECASE
            )

            classifications = []

            for line, section in sections:

                if not pattern.search(line):
                    continue

                if section == "required":
                    classifications.append("required")

                elif section == "preferred":
                    classifications.append("preferred")

                elif any(
                    re.search(item, line, re.IGNORECASE)
                    for item in REQUIRED_PATTERNS
                ):
                    classifications.append("required")

                elif any(
                    re.search(item, line, re.IGNORECASE)
                    for item in PREFERRED_PATTERNS
                ):
                    classifications.append("preferred")

            if "required" in classifications:
                required[category].append(skill)

            elif "preferred" in classifications:
                preferred[category].append(skill)

            else:
                unspecified[category].append(skill)

    return {
        "required_skills": required,
        "preferred_skills": preferred,
        "unspecified_skills": unspecified
    }


# ============================================================
# 3. JOB DESCRIPTION QUALITY
# ============================================================

def assess_job_description(text, job_skills, classification):

    words = re.findall(
        r"\b[\w+#.-]+\b",
        str(text or "")
    )

    total_skills = len(clean_skill_list(job_skills))

    required_count = len(
        clean_skill_list(
            classification.get("required_skills", {})
        )
    )

    preferred_count = len(
        clean_skill_list(
            classification.get("preferred_skills", {})
        )
    )

    meaningful_requirements = required_count + preferred_count

    if len(words) < 8:

        status = "insufficient"
        message = (
            "The supplied text is too short to establish "
            "meaningful job requirements."
        )

    elif total_skills == 0:

        status = "insufficient"
        message = (
            "No recognised skills were detected "
            "in the job description."
        )

    elif meaningful_requirements == 0:

        status = "usable"
        message = (
            "Skills were detected, but none could be "
            "confidently classified as required or preferred."
        )

    else:

        status = "usable"
        message = (
            "Job description contains detectable information "
            "for a preliminary comparison."
        )

    return {
        "status": status,
        "word_count": len(words),
        "detected_skill_count": total_skills,
        "required_skill_count": required_count,
        "preferred_skill_count": preferred_count,
        "message": message
    }


# ============================================================
# 4. JOB TITLE EXTRACTION
# ============================================================

def extract_job_title(text):

    patterns = [
        r"(?:job title|position|role)\s*[:\-]\s*([^\n]+)",
        r"(?:hiring for|looking for|seeking)\s+(?:an?\s+)?([^\n.]+)"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            str(text or ""),
            re.IGNORECASE
        )

        if match:
            return match.group(1).strip()

    lines = [
        line.strip()
        for line in str(text or "").splitlines()
        if line.strip()
    ]

    return lines[0] if lines else "Not detected"


# ============================================================
# 5. EXPERIENCE REQUIREMENTS
# ============================================================

def extract_experience_requirement(text):

    text = str(text or "")

    patterns = [
        (
            r"(\d+(?:\.\d+)?)\s*(?:-|–|—|to)\s*\d+(?:\.\d+)?"
            r"\s*\+?\s*years?\s+(?:of\s+)?"
            r"[^.\n]{0,80}?\bexperience\b"
        ),
        (
            r"(?:minimum\s+of|at\s+least)\s+"
            r"(\d+(?:\.\d+)?)\s*years?"
        ),
        (
            r"(\d+(?:\.\d+)?)\s*\+?\s*years?"
            r"\s+(?:of\s+)?experience"
        ),
        (
            r"(\d+(?:\.\d+)?)\s*\+?\s*years?"
            r"\s+experience"
        )
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:
            return float(match.group(1))

    if re.search(
        r"\bentry[- ]level\b"
        r"|\bfresh graduates?\b"
        r"|\bno experience required\b",
        text,
        re.IGNORECASE
    ):
        return 0.0

    return None


def extract_candidate_experience(entities):

    entities = safe_dict(entities)

    for key in (
        "total_experience_years",
        "experience_years"
    ):

        value = entities.get(key)

        if isinstance(value, (int, float)):
            return float(value)

        if isinstance(value, str):

            match = re.search(
                r"\d+(?:\.\d+)?",
                value
            )

            if match:
                return float(match.group())

        if isinstance(value, (list, tuple)):

            numbers = []

            for item in value:

                if isinstance(item, (int, float)):
                    numbers.append(float(item))

                elif isinstance(item, str):

                    match = re.search(
                        r"\d+(?:\.\d+)?",
                        item
                    )

                    if match:
                        numbers.append(float(match.group()))

            if numbers:
                return max(numbers)

    return None


# ============================================================
# 6. EMPLOYMENT TYPE
# ============================================================

def extract_employment_type(text):

    employment_types = {
        "Full-time": r"\bfull[- ]time\b",
        "Part-time": r"\bpart[- ]time\b",
        "Internship": r"\binternship\b|\bintern\b",
        "Contract": r"\bcontract\b",
        "Temporary": r"\btemporary\b",
        "Freelance": r"\bfreelance\b",
        "Remote": r"\bremote\b",
        "Hybrid": r"\bhybrid\b",
        "On-site": r"\bon[- ]site\b"
    }

    return [
        name
        for name, pattern in employment_types.items()
        if re.search(pattern, str(text or ""), re.IGNORECASE)
    ]


# ============================================================
# 7. RESPONSIBILITIES
# ============================================================

def extract_responsibilities(text):

    pattern = (
        r"(?:responsibilities|key responsibilities|"
        r"what you will do|job duties|role overview)"
        r"\s*:?\s*\n"
        r"(.*?)(?=\n\s*(?:requirements|qualifications|"
        r"education|benefits|what we offer|skills|"
        r"preferred skills)\b|\Z)"
    )

    match = re.search(
        pattern,
        str(text or ""),
        re.IGNORECASE | re.DOTALL
    )

    if not match:
        return []

    results = []

    for line in match.group(1).splitlines():

        cleaned = re.sub(
            r"^[\s\-*•\d.)]+",
            "",
            line
        ).strip()

        if cleaned:
            results.append(cleaned)

    return list(dict.fromkeys(results))


# ============================================================
# 8. REQUIREMENT COMPARISON
# ============================================================

def compare_requirements(candidate_values, required_values):

    comparison = compare_skill_lists(
        clean_skill_list(candidate_values),
        clean_skill_list(required_values)
    )

    matched = clean_skill_list(
        comparison.get("matched_skills", [])
    )

    missing = clean_skill_list(
        comparison.get("missing_skills", [])
    )

    return {
        "matched": matched,
        "missing": missing,
        "total": len(matched) + len(missing)
    }


# ============================================================
# 9. EDUCATION LEVEL MATCHING
# ============================================================

EDUCATION_LEVELS = {
    "high_school": 1,
    "intermediate": 2,
    "diploma": 3,
    "associate": 3,
    "bachelors": 4,
    "masters": 5,
    "phd": 6
}


def get_education_level(values):

    text = " ".join(
        clean_skill_list(values)
    ).lower()

    patterns = [
        ("phd", r"\b(phd|doctorate|doctoral)\b"),
        ("masters", r"\b(master|masters|m\.sc|m\.s|mba)\b"),
        (
            "bachelors",
            r"\b(bachelor|bachelors|b\.sc|b\.s|b\.e|b\.tech)\b"
        ),
        ("associate", r"\bassociate degree\b"),
        ("diploma", r"\bdiploma\b"),
        (
            "intermediate",
            r"\b(intermediate|higher secondary|12th|hssc|a-levels)\b"
        ),
        (
            "high_school",
            r"\b(high school|matric|secondary school|10th|ssc)\b"
        )
    ]

    for level, pattern in patterns:

        if re.search(pattern, text):
            return EDUCATION_LEVELS[level]

    return None


def analyze_education(candidate_education, required_education):

    candidate_level = get_education_level(
        candidate_education
    )

    required_level = get_education_level(
        required_education
    )

    if not clean_skill_list(required_education):
        status = "not_specified"

    elif candidate_level is None or required_level is None:
        status = "unable_to_verify"

    elif candidate_level >= required_level:
        status = "met"

    else:
        status = "not_met"

    return {
        "status": status,
        "candidate_level": candidate_level,
        "required_level": required_level
    }


# ============================================================
# 10. ELIGIBILITY ANALYSIS
# ============================================================

def analyze_eligibility(
    resume_entities,
    job_requirements,
    resume_skills,
    job_classification
):

    resume_entities = safe_dict(resume_entities)
    job_requirements = safe_dict(job_requirements)
    job_classification = safe_dict(job_classification)

    candidate_skills = clean_skill_list(resume_skills)

    required_skills = clean_skill_list(
        job_classification.get("required_skills", {})
    )

    preferred_skills = clean_skill_list(
        job_classification.get("preferred_skills", {})
    )

    required_comparison = compare_skill_lists(
        candidate_skills,
        required_skills
    )

    preferred_comparison = compare_skill_lists(
        candidate_skills,
        preferred_skills
    )

    matched_required = clean_skill_list(
        required_comparison.get("matched_skills", [])
    )

    missing_required = clean_skill_list(
        required_comparison.get("missing_skills", [])
    )

    matched_preferred = clean_skill_list(
        preferred_comparison.get("matched_skills", [])
    )

    missing_preferred = clean_skill_list(
        preferred_comparison.get("missing_skills", [])
    )

    education = analyze_education(
        resume_entities.get("education", []),
        job_requirements.get("education", [])
    )

    candidate_experience = extract_candidate_experience(
        resume_entities
    )

    required_experience = job_requirements.get(
        "experience_years"
    )

    if required_experience is None:
        experience_status = "not_specified"

    elif candidate_experience is None:
        experience_status = "unable_to_verify"

    elif candidate_experience >= required_experience:
        experience_status = "met"

    else:
        experience_status = "not_met"

    certifications = compare_requirements(
        resume_entities.get("certifications", []),
        job_requirements.get("certifications", [])
    )

    required_count = len(required_skills)

    skill_coverage = (
        round(
            len(matched_required) / required_count * 100,
            2
        )
        if required_count else None
    )

    reasons = []

    if missing_required:
        reasons.append("Missing required skills")

    if education["status"] == "not_met":
        reasons.append("Education requirement not met")

    if education["status"] == "unable_to_verify":
        reasons.append("Education requirement needs verification")

    if experience_status == "not_met":
        reasons.append("Insufficient experience")

    if experience_status == "unable_to_verify":
        reasons.append("Experience needs verification")

    if certifications["missing"]:
        reasons.append("Missing required certifications")

    blocking_issues = (
        bool(missing_required)
        or education["status"] == "not_met"
        or experience_status == "not_met"
        or bool(certifications["missing"])
    )

    needs_verification = (
        education["status"] == "unable_to_verify"
        or experience_status == "unable_to_verify"
    )

    has_requirements = (
        bool(required_skills)
        or bool(clean_skill_list(job_requirements.get("education", [])))
        or required_experience is not None
        or bool(clean_skill_list(job_requirements.get("certifications", [])))
    )

    if not has_requirements:
        status = "insufficient_information"

    elif blocking_issues:
        status = "not_fully_eligible"

    elif needs_verification:
        status = "requires_verification"

    else:
        status = "eligible"

    return {
        "eligibility_status": status,
        "eligibility_reasons": reasons,

        "skills": {
            "required": {
                "matched": matched_required,
                "missing": missing_required
            },

            "preferred": {
                "matched": matched_preferred,
                "missing": missing_preferred
            },

            "coverage_percentage": skill_coverage
        },

        "education": education,

        "experience": {
            "candidate_years": candidate_experience,
            "required_years": required_experience,
            "status": experience_status
        },

        "certifications": certifications
    }


# ============================================================
# 11. CONSOLIDATE SKILL RESULTS
# ============================================================

def get_skill_gap_summary(skill_gap, eligibility):

    skill_gap = safe_dict(skill_gap)
    eligibility = safe_dict(eligibility)

    eligibility_skills = safe_dict(
        eligibility.get("skills")
    )

    required = safe_dict(
        eligibility_skills.get("required")
    )

    preferred = safe_dict(
        eligibility_skills.get("preferred")
    )

    # Prefer skill-gap results when supplied.
    # Use eligibility results as a fallback.

    if "matched_skills" in skill_gap:
        matched = clean_skill_list(
            skill_gap.get("matched_skills")
        )
    else:
        matched = clean_skill_list(
            required.get("matched", [])
        )

    if "missing_skills" in skill_gap:
        missing = clean_skill_list(
            skill_gap.get("missing_skills")
        )
    else:
        missing = clean_skill_list(
            required.get("missing", [])
        )

    if "matched_preferred_skills" in skill_gap:
        matched_preferred = clean_skill_list(
            skill_gap.get("matched_preferred_skills")
        )
    else:
        matched_preferred = clean_skill_list(
            preferred.get("matched", [])
        )

    if "missing_preferred_skills" in skill_gap:
        missing_preferred = clean_skill_list(
            skill_gap.get("missing_preferred_skills")
        )
    else:
        missing_preferred = clean_skill_list(
            preferred.get("missing", [])
        )

    return {
        "matched_skills": matched,
        "missing_skills": missing,

        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred,

        "total_matched_skills": len(matched),
        "total_missing_skills": len(missing),

        "skill_gap_analysis": skill_gap
    }


# ============================================================
# 12. MAIN ANALYSIS PIPELINE
# ============================================================

def analyze_resume(resume_text, job_description):

    resume_text = str(resume_text or "")
    job_description = str(job_description or "")

    if not resume_text.strip():
        raise ValueError("Resume text is empty.")

    if not job_description.strip():
        raise ValueError("Job description is empty.")

    # --------------------------------------------------------
    # A. EXTRACT SKILLS
    # --------------------------------------------------------

    resume_skills = normalize_skill_dictionary(
        extract_skills(resume_text)
    )

    job_skills = normalize_skill_dictionary(
        extract_skills(job_description)
    )

    resume_skill_list = clean_skill_list(
        resume_skills
    )

    job_skill_list = clean_skill_list(
        job_skills
    )

    # --------------------------------------------------------
    # B. CLASSIFY JOB SKILLS
    # --------------------------------------------------------

    job_classification = classify_job_skills(
        job_description,
        job_skills
    )

    required_job_skills = clean_skill_list(
        job_classification.get("required_skills", {})
    )

    preferred_job_skills = clean_skill_list(
        job_classification.get("preferred_skills", {})
    )

    unspecified_job_skills = clean_skill_list(
        job_classification.get("unspecified_skills", {})
    )

    # --------------------------------------------------------
    # C. JOB DESCRIPTION QUALITY
    # --------------------------------------------------------

    job_quality = assess_job_description(
        job_description,
        job_skills,
        job_classification
    )

    # --------------------------------------------------------
    # D. ENTITY EXTRACTION
    # --------------------------------------------------------

    resume_entities = safe_dict(
        extract_entities(resume_text)
    )

    job_entities = safe_dict(
        extract_entities(job_description)
    )

    # --------------------------------------------------------
    # E. JOB REQUIREMENTS
    # --------------------------------------------------------

    job_requirements = {

        "job_title": extract_job_title(
            job_description
        ),

        "education": clean_list(
            job_entities.get("education", [])
        ),

        "education_details": clean_list(
            job_entities.get("education_details", [])
        ),

        "experience_years": extract_experience_requirement(
            job_description
        ),

        "certifications": clean_list(
            job_entities.get("certifications", [])
        ),

        "training": clean_list(
            job_entities.get("training", [])
        ),

        "employment_type": extract_employment_type(
            job_description
        ),

        "responsibilities": extract_responsibilities(
            job_description
        )
    }

    # --------------------------------------------------------
    # F. ELIGIBILITY ANALYSIS
    # --------------------------------------------------------

    eligibility = analyze_eligibility(
        resume_entities,
        job_requirements,
        resume_skills,
        job_classification
    )

    # --------------------------------------------------------
    # G. SKILL GAP ANALYSIS
    # --------------------------------------------------------

    skill_gap = analyze_skill_gap(
        resume_skills,
        job_skills,

        required_skills=required_job_skills,

        preferred_skills=preferred_job_skills,

        job_description_sufficient=(
            job_quality.get("status") == "usable"
        )
    )

    skill_gap = safe_dict(skill_gap)

    # --------------------------------------------------------
    # H. CONSOLIDATE SKILL RESULTS
    # --------------------------------------------------------

    skill_summary = get_skill_gap_summary(
        skill_gap,
        eligibility
    )

    matched_skills = skill_summary["matched_skills"]
    missing_skills = skill_summary["missing_skills"]

    matched_preferred_skills = (
        skill_summary["matched_preferred_skills"]
    )

    missing_preferred_skills = (
        skill_summary["missing_preferred_skills"]
    )

    # --------------------------------------------------------
    # I. ENSURE COVERAGE IS CONSISTENT
    # --------------------------------------------------------

    required_count = len(required_job_skills)

    matched_required_count = len(
        matched_skills
    )

    if required_count > 0:

        calculated_coverage = round(
            matched_required_count / required_count * 100,
            2
        )

        coverage_available = True

    else:

        calculated_coverage = None
        coverage_available = False

    # Keep the skill-gap result consistent with the
    # final consolidated matched/missing skill lists.

    skill_gap["matched_skills"] = matched_skills
    skill_gap["missing_skills"] = missing_skills

    skill_gap["matched_preferred_skills"] = (
        matched_preferred_skills
    )

    skill_gap["missing_preferred_skills"] = (
        missing_preferred_skills
    )

    skill_gap["required_skills"] = required_job_skills
    skill_gap["preferred_skills"] = preferred_job_skills

    skill_gap["total_matched"] = len(matched_skills)
    skill_gap["total_missing"] = len(missing_skills)
    skill_gap["total_required"] = required_count

    skill_gap["skill_coverage"] = calculated_coverage
    skill_gap["required_skill_coverage"] = calculated_coverage
    skill_gap["coverage_available"] = coverage_available

    # --------------------------------------------------------
    # J. TEXT PREPROCESSING
    # --------------------------------------------------------

    processed_resume = preprocess_text(
        resume_text
    )

    processed_job = preprocess_text(
        job_description
    )

    # --------------------------------------------------------
    # K. TEXT SIMILARITY
    # --------------------------------------------------------

    similarity = None

    if processed_resume and processed_job:

        similarity = calculate_similarity(
            processed_resume,
            processed_job
        )

    # --------------------------------------------------------
    # L. FINAL REPORT
    # --------------------------------------------------------

    return {

        "job_requirements": job_requirements,

        "job_description_quality": job_quality,

        "resume_profile": resume_entities,

        "entities": resume_entities,

        "extracted_skills": resume_skills,

        "resume_skills": resume_skills,

        "required_skills": required_job_skills,

        "preferred_skills": preferred_job_skills,

        "unspecified_job_skills": unspecified_job_skills,

        "all_job_skills": job_skills,

        "resume_skill_list": resume_skill_list,

        "job_skill_list": job_skill_list,

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "matched_preferred_skills": (
            matched_preferred_skills
        ),

        "missing_preferred_skills": (
            missing_preferred_skills
        ),

        "total_matched_skills": len(matched_skills),

        "total_missing_skills": len(missing_skills),

        "eligibility_analysis": eligibility,

        "skill_gap_analysis": skill_gap,

        "similarity_score": similarity
    }