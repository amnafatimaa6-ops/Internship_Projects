
# ============================================================
# AI RESUME SKILL EXTRACTOR
# MODULE: SKILL GAP ANALYSIS ENGINE
# VERSION: 5.0
# ============================================================

import re


# ============================================================
# 1. SKILL ALIASES
# ============================================================

SKILL_ALIASES = {

    # Programming
    "py": "python",
    "cpp": "c++",
    "c plus plus": "c++",
    "js": "javascript",

    # Databases
    "postgres": "postgresql",
    "postgre sql": "postgresql",
    "mongo": "mongodb",

    # Data tools
    "powerbi": "power bi",
    "ms power bi": "power bi",
    "microsoft power bi": "power bi",
    "ms excel": "excel",
    "microsoft excel": "excel",

    # Data science
    "eda": "exploratory data analysis",
    "data visualisation": "data visualization",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "sklearn": "scikit learn",
    "scikit-learn": "scikit learn",

    # Version control
    "version control": "git",
    "version control systems": "git",
    "source control": "git",

    # Agile
    "agile development": "agile",
    "agile methodologies": "agile",
    "agile methodology": "agile",

    # Web
    "html5": "html",
    "css3": "css",

    # Common terminology
    "ms office": "microsoft office",
    "power bi desktop": "power bi",
    "data visualisation": "data visualization",
    "natural language processing": "nlp",
    "artificial intelligence": "artificial intelligence"
}


# ============================================================
# 2. SKILL NORMALIZATION
# ============================================================

def normalize_skill(skill):
    """
    Convert equivalent skill names into canonical forms.
    """

    if skill is None:
        return ""

    value = str(skill).strip().casefold()

    value = value.replace("&", " and ")

    value = re.sub(
        r"\s+",
        " ",
        value
    ).strip()

    # First check direct aliases
    if value in SKILL_ALIASES:
        return SKILL_ALIASES[value]

    # Normalize punctuation for matching
    lookup = re.sub(
        r"[-_]+",
        " ",
        value
    )

    lookup = re.sub(
        r"\s+",
        " ",
        lookup
    ).strip()

    return SKILL_ALIASES.get(
        lookup,
        lookup
    )


# ============================================================
# 3. FLATTEN SKILL STRUCTURES
# ============================================================

def flatten_skills(skill_dictionary):
    """
    Accept:
    - Strings
    - Lists
    - Tuples
    - Sets
    - Nested dictionaries
    - Nested lists

    Return unique, flattened skill names.
    """

    results = []
    seen = set()

    def collect(value):

        if value is None:
            return

        if isinstance(value, str):

            skill = value.strip()

            if not skill:
                return

            key = normalize_skill(skill)

            if key and key not in seen:

                results.append(skill)
                seen.add(key)

        elif isinstance(value, dict):

            for nested_value in value.values():
                collect(nested_value)

        elif isinstance(value, (list, tuple, set)):

            for nested_value in value:
                collect(nested_value)

    collect(skill_dictionary)

    return results


# ============================================================
# 4. CATEGORY NORMALIZATION
# ============================================================

def _normalise_category_name(category):

    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(category).casefold()
    ).strip("_")


# ============================================================
# 5. CATEGORY DICTIONARY
# ============================================================

def _category_dictionary(skills):
    """
    Normalize category names and flatten their skills.
    """

    if not isinstance(skills, dict):
        return {}

    result = {}

    for category, values in skills.items():

        key = _normalise_category_name(category)

        if key not in result:
            result[key] = []

        result[key].extend(
            flatten_skills(values)
        )

        result[key] = flatten_skills(
            result[key]
        )

    return result


# ============================================================
# 6. CANONICAL SKILL MAP
# ============================================================

def _skill_map(skills):
    """
    Map canonical skill names to original display names.
    """

    result = {}

    for skill in flatten_skills(skills):

        key = normalize_skill(skill)

        if key and key not in result:
            result[key] = skill

    return result


# ============================================================
# 7. SKILL LIST COMPARISON
# ============================================================

def compare_skill_lists(
    candidate_skills,
    target_skills
):
    """
    Compare candidate skills against required skills.

    Returns:
    - Matched skills
    - Missing skills
    - Extra skills
    - Accurate unique counts
    """

    candidate_map = _skill_map(
        candidate_skills
    )

    target_map = _skill_map(
        target_skills
    )

    matched = []
    missing = []
    extra = []

    for key, original_name in target_map.items():

        if key in candidate_map:

            matched.append(original_name)

        else:

            missing.append(original_name)

    for key, original_name in candidate_map.items():

        if key not in target_map:

            extra.append(original_name)

    matched.sort(key=str.casefold)
    missing.sort(key=str.casefold)
    extra.sort(key=str.casefold)

    return {

        "matched_skills": matched,

        "missing_skills": missing,

        "extra_skills": extra,

        "total": len(target_map),

        "matched_count": len(matched),

        "missing_count": len(missing)
    }


# ============================================================
# 8. COVERAGE CALCULATION
# ============================================================

def calculate_coverage(
    matched_count,
    total_count
):
    """
    Calculate percentage coverage safely.
    """

    if not total_count:
        return None

    return round(
        (matched_count / total_count) * 100,
        2
    )


# ============================================================
# 9. CATEGORY ANALYSIS
# ============================================================

def analyze_categories(
    resume_skills,
    job_skills
):
    """
    Calculate skill coverage independently
    for every job category.
    """

    job_categories = _category_dictionary(
        job_skills
    )

    if not job_categories:

        job_list = flatten_skills(
            job_skills
        )

        if job_list:

            job_categories = {
                "all_skills": job_list
            }

    candidate_all = flatten_skills(
        resume_skills
    )

    category_results = {}

    matched_categories = []
    missing_categories = []

    for category, target_list in job_categories.items():

        comparison = compare_skill_lists(
            candidate_all,
            target_list
        )

        matched = comparison["matched_skills"]
        missing = comparison["missing_skills"]

        total = comparison["total"]

        matched_count = comparison["matched_count"]

        coverage = calculate_coverage(
            matched_count,
            total
        )

        category_results[category] = {

            "matched_skills": matched,

            "missing_skills": missing,

            "coverage": coverage,

            "matched_count": matched_count,

            "missing_count": len(missing),

            "total_required": total
        }

        if matched:
            matched_categories.append(category)

        if missing:
            missing_categories.append(category)

    # Overall unique skills comparison

    unique_job_skills = flatten_skills(
        job_skills
    )

    overall_comparison = compare_skill_lists(
        candidate_all,
        unique_job_skills
    )

    overall_coverage = calculate_coverage(
        overall_comparison["matched_count"],
        overall_comparison["total"]
    )

    return {

        "categories": category_results,

        "matched_skills": overall_comparison[
            "matched_skills"
        ],

        "missing_skills": overall_comparison[
            "missing_skills"
        ],

        "matched_skill_categories": sorted(
            matched_categories
        ),

        "missing_skill_categories": sorted(
            missing_categories
        ),

        "skill_coverage": overall_coverage,

        "total_matched": overall_comparison[
            "matched_count"
        ],

        "total_missing": overall_comparison[
            "missing_count"
        ],

        "total_required": overall_comparison[
            "total"
        ]
    }


# ============================================================
# 10. REQUIRED AND PREFERRED SKILL ANALYSIS
# ============================================================

def analyze_skill_priority(
    resume_skills,
    target_skills
):
    """
    Analyse required or preferred skills independently.
    """

    candidate_skills = flatten_skills(
        resume_skills
    )

    target_list = flatten_skills(
        target_skills
    )

    comparison = compare_skill_lists(
        candidate_skills,
        target_list
    )

    coverage = calculate_coverage(
        comparison["matched_count"],
        comparison["total"]
    )

    return {

        "required_skills": target_list,

        "matched_skills": comparison[
            "matched_skills"
        ],

        "missing_skills": comparison[
            "missing_skills"
        ],

        "extra_skills": comparison[
            "extra_skills"
        ],

        "coverage": coverage,

        "matched_count": comparison[
            "matched_count"
        ],

        "missing_count": comparison[
            "missing_count"
        ],

        "total": comparison[
            "total"
        ]
    }


# ============================================================
# 11. EXTRA CANDIDATE SKILLS
# ============================================================

def analyze_extra_skills(
    resume_skills,
    job_skills
):

    comparison = compare_skill_lists(
        resume_skills,
        job_skills
    )

    return comparison["extra_skills"]


# ============================================================
# 12. COVERAGE CLASSIFICATION
# ============================================================

def get_coverage_level(coverage):

    if coverage is None:
        return "Insufficient Data"

    if coverage >= 85:
        return "Excellent"

    if coverage >= 70:
        return "Good"

    if coverage >= 50:
        return "Moderate"

    if coverage > 0:
        return "Low"

    return "No Match"


# ============================================================
# 13. MAIN SKILL GAP ANALYZER
# ============================================================

def analyze_skill_gap(
    resume_skills,
    job_skills,
    required_skills=None,
    preferred_skills=None,
    job_description_sufficient=True
):
    """
    Complete skill gap analysis.

    Supports both categorized and flat skill inputs.
    """

    # A. Flatten resume skills

    resume_skill_list = flatten_skills(
        resume_skills
    )

    # B. Flatten job skills

    job_skill_list = flatten_skills(
        job_skills
    )

    # C. Category analysis

    category_analysis = analyze_categories(
        resume_skills,
        job_skills
    )

    # D. Required skills

    # FIXED: Assignment is no longer commented out.

    required_source = (
        required_skills
        if required_skills is not None
        else job_skills
    )

    required_analysis = analyze_skill_priority(
        resume_skill_list,
        required_source
    )

    # E. Preferred skills

    preferred_analysis = analyze_skill_priority(
        resume_skill_list,
        preferred_skills
    )

    # F. Extra candidate skills

    extra_skills = analyze_extra_skills(
        resume_skill_list,
        job_skill_list
    )

    # G. Coverage

    required_coverage = required_analysis[
        "coverage"
    ]

    preferred_coverage = preferred_analysis[
        "coverage"
    ]

    detected_coverage = category_analysis[
        "skill_coverage"
    ]

    overall_coverage = (
        required_coverage
        if job_description_sufficient
        else None
    )

    # H. Weighted coverage

    required_count = required_analysis["total"]

    preferred_count = preferred_analysis["total"]

    if required_count and preferred_count:

        weighted_coverage = (
            required_coverage * 0.70
            + preferred_coverage * 0.30
        )

    elif required_count:

        weighted_coverage = required_coverage

    elif preferred_count:

        weighted_coverage = preferred_coverage

    else:

        weighted_coverage = None

    # I. Category information

    required_categories = list(
        category_analysis["categories"].keys()
    )

    # J. Final result

    return {

        # Categories

        "categories": category_analysis[
            "categories"
        ],

        "required_skill_categories": required_categories,

        "matched_skill_categories": category_analysis[
            "matched_skill_categories"
        ],

        "missing_skill_categories": category_analysis[
            "missing_skill_categories"
        ],

        # Required skills

        "required_skills": required_analysis[
            "required_skills"
        ],

        "matched_skills": required_analysis[
            "matched_skills"
        ],

        "missing_skills": required_analysis[
            "missing_skills"
        ],

        # Preferred skills

        "preferred_skills": preferred_analysis[
            "required_skills"
        ],

        "matched_preferred_skills": preferred_analysis[
            "matched_skills"
        ],

        "missing_preferred_skills": preferred_analysis[
            "missing_skills"
        ],

        # Extra skills

        "extra_skills": extra_skills,

        # Coverage

        "skill_coverage": overall_coverage,

        "detected_skill_coverage": detected_coverage,

        "required_skill_coverage": required_coverage,

        "preferred_skill_coverage": preferred_coverage,

        "coverage_available": (
            job_description_sufficient
            and required_coverage is not None
        ),

        "coverage_level": get_coverage_level(
            overall_coverage
        ),

        # Counts

        "total_matched": required_analysis[
            "matched_count"
        ],

        "total_missing": required_analysis[
            "missing_count"
        ],

        "total_required": required_analysis[
            "total"
        ],

        "total_preferred": preferred_analysis[
            "total"
        ],

        # Detailed analysis

        "required_skill_analysis": required_analysis,

        "preferred_skill_analysis": preferred_analysis,

        "category_analysis": category_analysis,

        # Weighted coverage

        "weighted_coverage": (
            round(weighted_coverage, 2)
            if weighted_coverage is not None
            else None
        )
    }


# ============================================================
# 14. TESTING
# ============================================================

if __name__ == "__main__":

    resume_skills = {

        "Programming Languages": [
            "Python",
            "SQL"
        ],

        "Data Science": [
            "Data Analysis",
            "Data Cleaning",
            "Exploratory Data Analysis",
            "Statistical Analysis"
        ],

        "Data Libraries": [
            "Excel",
            "Matplotlib",
            "NumPy",
            "Pandas",
            "Power BI",
            "Tableau"
        ],

        "Databases": [
            "PostgreSQL"
        ],

        "Cloud And Devops": [
            "Git"
        ]
    }

    job_skills = {

        "Programming Languages": [
            "Python",
            "SQL"
        ],

        "Data Science": [
            "Data Analysis",
            "Data Cleaning",
            "Data Quality",
            "Exploratory Data Analysis",
            "Statistical Analysis",
            "Business Intelligence",
            "Data Science",
            "Data Visualization"
        ],

        "Data Libraries": [
            "Excel",
            "Matplotlib",
            "NumPy",
            "Pandas",
            "Power BI",
            "Tableau"
        ],

        "Databases": [
            "PostgreSQL"
        ],

        "Cloud And Devops": [
            "Git",
            "GitHub"
        ],

        "Professional Skills": [
            "Attention to Detail",
            "Communication",
            "Problem Solving"
        ]
    }

    results = analyze_skill_gap(
        resume_skills,
        job_skills
    )

    print("\nSKILL GAP ANALYSIS")
    print("=" * 55)

    print(
        "\nOverall Coverage:",
        results["skill_coverage"]
    )

    print(
        "Coverage Level:",
        results["coverage_level"]
    )

    print(
        "Matched:",
        results["total_matched"]
    )

    print(
        "Missing:",
        results["total_missing"]
    )

    print(
        "Total Required:",
        results["total_required"]
    )

    print("\nMATCHED SKILLS")
    print(results["matched_skills"])

    print("\nMISSING SKILLS")
    print(results["missing_skills"])

    print("\nEXTRA SKILLS")
    print(results["extra_skills"])

    print("\nCATEGORY BREAKDOWN")

    for category, data in results["categories"].items():

        print(f"\n{category.upper()}")

        print("Coverage:", data["coverage"])

        print("Matched:", data["matched_skills"])

        print("Missing:", data["missing_skills"])

    print("\nTEST COMPLETED")
