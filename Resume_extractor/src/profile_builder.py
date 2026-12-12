
# ============================================================
# AI RESUME SKILL EXTRACTOR
# MODULE: STRUCTURED CANDIDATE PROFILE BUILDER
# VERSION 2.0
# ============================================================

from collections.abc import Mapping
from math import isfinite


# ------------------------------------------------------------
# 1. SAFE DATA ACCESS
# ------------------------------------------------------------

def _get_mapping(data, key):
    if not isinstance(data, Mapping):
        return {}

    value = data.get(key, {})
    return value if isinstance(value, Mapping) else {}


def _get_value(data, key, default=None):
    if not isinstance(data, Mapping):
        return default

    return data.get(key, default)


def _get_list(data, key):
    """
    Convert supported values into a list.

    Preserves dictionaries because projects and work
    experience may contain structured records.
    """

    if not isinstance(data, Mapping):
        return []

    value = data.get(key, [])

    if value is None:
        return []

    if isinstance(value, list):
        return value.copy()

    if isinstance(value, (tuple, set)):
        return list(value)

    if isinstance(value, (str, Mapping)):
        return [value] if value else []

    return [value]


# ------------------------------------------------------------
# 2. DATA NORMALIZATION
# ------------------------------------------------------------

def _clean_list(values):
    """
    Clean primitive values and remove duplicates.

    Structured dictionaries are intentionally excluded.
    Use _clean_records() for structured entity data.
    """

    if values is None:
        return []

    if isinstance(values, (str, int, float)):
        values = [values]

    cleaned = []
    seen = set()

    for value in values:

        if isinstance(value, bool):
            continue

        if not isinstance(value, (str, int, float)):
            continue

        value = str(value).strip()

        if not value:
            continue

        normalized = value.casefold()

        if normalized not in seen:
            cleaned.append(value)
            seen.add(normalized)

    return cleaned


def _clean_records(values):
    """
    Preserve structured records while removing duplicates.

    Supports:
    - Strings
    - Numbers
    - Dictionaries
    """

    if values is None:
        return []

    if isinstance(values, (str, Mapping, int, float)):
        values = [values]

    cleaned = []
    seen = set()

    for value in values:

        if isinstance(value, bool):
            continue

        if isinstance(value, Mapping):
            record = dict(value)
            identity = repr(sorted(record.items(), key=lambda x: str(x[0])))

        elif isinstance(value, (str, int, float)):
            record = str(value).strip()

            if not record:
                continue

            identity = record.casefold()

        else:
            continue

        if identity not in seen:
            cleaned.append(record)
            seen.add(identity)

    return cleaned


def _get_score(data, key, default=0.0):
    value = _get_value(data, key, default)

    if isinstance(value, bool):
        return default

    try:
        value = float(value)

        if isfinite(value):
            return value

    except (TypeError, ValueError):
        pass

    return default


# ------------------------------------------------------------
# 3. RECURSIVE SKILL NORMALIZATION
# ------------------------------------------------------------

def _flatten_values(values):
    """
    Recursively flatten nested skill structures.

    Example:
    [['Python', 'SQL'], ['Pandas']] becomes
    ['Python', 'SQL', 'Pandas'].
    """

    flattened = []

    if values is None:
        return flattened

    if isinstance(values, Mapping):
        for value in values.values():
            flattened.extend(_flatten_values(value))

    elif isinstance(values, (list, tuple, set)):
        for value in values:
            flattened.extend(_flatten_values(value))

    elif isinstance(values, (str, int, float)):
        flattened.append(values)

    return flattened


def _normalize_skill_categories(skills):
    """
    Normalize categorized skills.

    Supports nested lists within category values.
    """

    if not isinstance(skills, Mapping):
        return {}

    normalized = {}

    for category, values in skills.items():

        category_name = str(category).strip()

        if not category_name:
            continue

        category_skills = _clean_list(
            _flatten_values(values)
        )

        if category_skills:
            normalized[category_name] = category_skills

    return normalized


def _flatten_skill_categories(skills):
    flattened = []

    if not isinstance(skills, Mapping):
        return []

    for category_skills in skills.values():
        flattened.extend(_flatten_values(category_skills))

    return _clean_list(flattened)


def _get_detected_domains(skills):
    if not isinstance(skills, Mapping):
        return []

    return sorted(
        category
        for category, detected in skills.items()
        if _flatten_values(detected)
    )


# ------------------------------------------------------------
# 4. ENTITY EXTRACTION
# ------------------------------------------------------------

def _extract_candidate_entities(entities):
    """
    Preserve extracted candidate information.

    Supports both ordinary text entities and structured
    records such as project dictionaries.
    """

    entity_fields = {

        "education": "education",

        "education_details": "education_details",

        "experience_years": "experience_years",

        "employment_dates": "employment_dates",

        "work_experience": "work_experience",

        "training": "training",

        "certifications": "certifications",

        "projects": "projects",

        "achievements": "achievements",

        "languages": "languages",

        "publications": "publications",

        "volunteering": "volunteering",

        "awards": "awards",

        "contact_information": "contact_information",

        "candidate_name": "candidate_name",

        "emails": "emails",

        "phone_numbers": "phone_numbers",

        "urls": "urls"
    }

    profile_entities = {}

    for profile_key, source_key in entity_fields.items():

        values = _get_list(entities, source_key)

        if profile_key == "projects":
            profile_entities[profile_key] = _clean_records(values)

        elif profile_key in {
            "work_experience",
            "education_details",
            "contact_information"
        }:
            profile_entities[profile_key] = _clean_records(values)

        else:
            profile_entities[profile_key] = _clean_list(
                _flatten_values(values)
            )

    return profile_entities


# ------------------------------------------------------------
# 5. CANDIDATE PROFILE STATISTICS
# ------------------------------------------------------------

def _build_profile_statistics(profile):

    skills = profile["all_skills"]
    categories = profile["skills"]
    entities = profile["entities"]

    return {

        "total_skills": len(skills),

        "total_skill_categories": len(categories),

        "total_education_records": (
            len(entities["education"])
            + len(entities["education_details"])
        ),

        "total_experience_records": len(
            entities["work_experience"]
        ),

        "total_certifications": len(
            entities["certifications"]
        ),

        "total_training_records": len(
            entities["training"]
        ),

        "total_projects": len(
            entities["projects"]
        ),

        "total_achievements": len(
            entities["achievements"]
        )
    }


# ------------------------------------------------------------
# 6. PROFILE COMPLETENESS
# ------------------------------------------------------------

def _calculate_profile_completeness(profile):

    entities = profile["entities"]

    sections = {

        "skills": bool(profile["all_skills"]),

        "education": bool(
            entities["education"]
            or entities["education_details"]
        ),

        "experience": bool(
            entities["experience_years"]
            or entities["employment_dates"]
            or entities["work_experience"]
        ),

        "certifications": bool(
            entities["certifications"]
        ),

        "training": bool(entities["training"]),

        "projects": bool(entities["projects"]),

        "achievements": bool(entities["achievements"]),

        "languages": bool(entities["languages"])
    }

    completed = sum(sections.values())
    total = len(sections)

    percentage = round(
        (completed / total) * 100,
        2
    ) if total else 0.0

    return {

        "percentage": percentage,

        "completed_sections": completed,

        "total_sections": total,

        "missing_sections": [
            section
            for section, available in sections.items()
            if not available
        ],

        "section_status": sections
    }


# ------------------------------------------------------------
# 7. JOB MATCH ANALYSIS
# ------------------------------------------------------------

def _normalize_skill_input(values):
    """
    Convert categorized or flattened skill data
    into a clean unique list.
    """

    if isinstance(values, Mapping):
        return _clean_list(_flatten_values(values))

    return _clean_list(_flatten_values(values))


def _build_job_match(analysis, skill_gap):

    required_raw = _get_value(
        analysis,
        "required_skills",
        []
    )

    matched_raw = _get_value(
        skill_gap,
        "matched_skills",
        []
    )

    missing_raw = _get_value(
        skill_gap,
        "missing_skills",
        []
    )

    required_categories = _normalize_skill_categories(
        required_raw
    )

    matched_categories = _normalize_skill_categories(
        matched_raw
    )

    missing_categories = _normalize_skill_categories(
        missing_raw
    )

    required_skills = _normalize_skill_input(
        required_raw
    )

    matched_skills = _normalize_skill_input(
        matched_raw
    )

    missing_skills = _normalize_skill_input(
        missing_raw
    )

    return {

        "required_skills": required_skills,

        "required_skill_categories": required_categories,

        "matched_skills": matched_skills,

        "matched_skill_categories": matched_categories,

        "missing_skills": missing_skills,

        "missing_skill_categories": missing_categories,

        "skill_coverage": _get_score(
            skill_gap,
            "skill_coverage"
        ),

        "text_similarity": _get_score(
            analysis,
            "similarity_score"
        ),

        "eligibility_analysis": _get_mapping(
            analysis,
            "eligibility_analysis"
        )
    }


# ------------------------------------------------------------
# 8. MAIN CANDIDATE PROFILE BUILDER
# ------------------------------------------------------------

def build_candidate_profile(analysis):
    """
    Build a structured candidate profile.

    Integrates:
    - Skill extraction
    - Entity extraction
    - Skill gap analysis
    - Text similarity
    - Candidate information

    Preserves structured project and experience records.
    """

    if not isinstance(analysis, Mapping):
        raise TypeError(
            "Analysis must be a dictionary or mapping."
        )

    # --------------------------------------------------------
    # A. EXTRACT ANALYSIS COMPONENTS
    # --------------------------------------------------------

    entities = _get_mapping(
        analysis,
        "entities"
    )

    extracted_skills = _normalize_skill_categories(
        _get_mapping(analysis, "extracted_skills")
    )

    skill_gap = _get_mapping(
        analysis,
        "skill_gap_analysis"
    )

    # --------------------------------------------------------
    # B. EXTRACT CANDIDATE INFORMATION
    # --------------------------------------------------------

    candidate_entities = _extract_candidate_entities(
        entities
    )

    all_skills = _flatten_skill_categories(
        extracted_skills
    )

    # --------------------------------------------------------
    # C. BUILD CANDIDATE PROFILE
    # --------------------------------------------------------

    candidate_profile = {

        "candidate_name": (
            candidate_entities["candidate_name"][0]
            if candidate_entities["candidate_name"]
            else None
        ),

        "emails": candidate_entities["emails"],

        "phone_numbers": candidate_entities["phone_numbers"],

        "urls": candidate_entities["urls"],

        "detected_domains": _get_detected_domains(
            extracted_skills
        ),

        "skills": extracted_skills,

        "all_skills": all_skills,

        "entities": candidate_entities,

        # Backward-compatible entity fields

        "education": candidate_entities["education"],

        "education_details": candidate_entities[
            "education_details"
        ],

        "experience_years": candidate_entities[
            "experience_years"
        ],

        "employment_dates": candidate_entities[
            "employment_dates"
        ],

        "work_experience": candidate_entities[
            "work_experience"
        ],

        "training": candidate_entities["training"],

        "certifications": candidate_entities[
            "certifications"
        ],

        "projects": candidate_entities["projects"],

        "achievements": candidate_entities[
            "achievements"
        ],

        "languages": candidate_entities["languages"]
    }

    # --------------------------------------------------------
    # D. PROFILE STATISTICS
    # --------------------------------------------------------

    candidate_profile["statistics"] = (
        _build_profile_statistics(candidate_profile)
    )

    # --------------------------------------------------------
    # E. PROFILE COMPLETENESS
    # --------------------------------------------------------

    candidate_profile["completeness"] = (
        _calculate_profile_completeness(candidate_profile)
    )

    # --------------------------------------------------------
    # F. JOB MATCH INFORMATION
    # --------------------------------------------------------

    job_match = _build_job_match(
        analysis,
        skill_gap
    )

    # --------------------------------------------------------
    # G. FINAL RESULT
    # --------------------------------------------------------

    return {

        "candidate_profile": candidate_profile,

        "job_match": job_match
    }


# ------------------------------------------------------------
# 9. TESTING
# ------------------------------------------------------------

if __name__ == "__main__":

    sample_analysis = {

        "entities": {

            "candidate_name": ["Hamza Rahman"],

            "emails": ["hamza@example.com"],

            "phone_numbers": ["+92 300 1234567"],

            "urls": ["https://github.com/hamza"],

            "education": ["BS Computer Science"],

            "projects": [

                {
                    "name": "Resume AI Skill Extractor",
                    "description": "Resume analysis application",
                    "technologies": [
                        "Python",
                        "Streamlit",
                        "Scikit-learn"
                    ],
                    "url": "https://github.com/hamza/resume-ai"
                }

            ]
        },

        "extracted_skills": {

            "programming_languages": [
                "Python",
                "C++"
            ],

            "data_science": [
                "Pandas",
                "NumPy",
                "Data Analysis"
            ]
        },

        "required_skills": {

            "programming_languages": [
                "Python",
                "Java"
            ],

            "data_science": [
                "Pandas",
                "SQL"
            ]
        },

        "similarity_score": 72.5,

        "skill_gap_analysis": {

            "matched_skills": [
                "Python",
                "Pandas"
            ],

            "missing_skills": [
                "Java",
                "SQL"
            ],

            "skill_coverage": 50.0
        }
    }

    result = build_candidate_profile(sample_analysis)

    import pprint

    pprint.pprint(result)
