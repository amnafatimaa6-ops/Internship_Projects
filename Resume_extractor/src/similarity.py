
# ============================================================
# AI RESUME SKILL EXTRACTOR
# MODULE: ADVANCED TF-IDF SIMILARITY ANALYSIS
# ============================================================

import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ============================================================
# 1. TEXT NORMALIZATION
# ============================================================

def normalize_text(text):

    text = str(text or "").lower()

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# 2. TEXT TOKENIZATION
# ============================================================

def tokenize_text(text):

    return set(
        re.findall(
            r"\b[a-zA-Z][a-zA-Z0-9+#.]*\b",
            normalize_text(text)
        )
    )


# ============================================================
# 3. VOCABULARY EXTRACTION
# ============================================================

def extract_vocabulary(text):

    return sorted(
        tokenize_text(text)
    )


# ============================================================
# 4. TEXT OVERLAP ANALYSIS
# ============================================================

def analyze_vocabulary_overlap(
    resume_text,
    job_description
):

    resume_terms = tokenize_text(resume_text)

    job_terms = tokenize_text(job_description)

    shared = resume_terms.intersection(job_terms)

    resume_only = resume_terms - job_terms

    job_only = job_terms - resume_terms

    total_unique = len(
        resume_terms.union(job_terms)
    )

    overlap_percentage = (
        len(shared) / total_unique * 100
        if total_unique else 0.0
    )

    job_coverage = (
        len(shared) / len(job_terms) * 100
        if job_terms else 0.0
    )

    return {

        "shared_terms": sorted(shared),

        "resume_only_terms": sorted(resume_only),

        "job_only_terms": sorted(job_only),

        "shared_vocabulary_size": len(shared),

        "resume_vocabulary_size": len(resume_terms),

        "job_vocabulary_size": len(job_terms),

        "vocabulary_overlap_percentage": round(
            overlap_percentage, 2
        ),

        "job_vocabulary_coverage": round(
            job_coverage, 2
        )

    }


# ============================================================
# 5. TF-IDF VECTORIZATION
# ============================================================

def create_tfidf_matrix(
    resume_text,
    job_description
):

    documents = [
        resume_text,
        job_description
    ]

    vectorizer = TfidfVectorizer(

        stop_words="english",

        ngram_range=(1, 3),

        sublinear_tf=True,

        max_features=15000,

        min_df=1,

        max_df=1.0,

        strip_accents="unicode",

        lowercase=True,

        token_pattern=r"(?u)\b[\w][\w+#.-]*\b"

    )

    matrix = vectorizer.fit_transform(documents)

    return vectorizer, matrix


# ============================================================
# 6. TF-IDF SIMILARITY
# ============================================================

def calculate_tfidf_similarity(
    resume_text,
    job_description
):

    vectorizer, matrix = create_tfidf_matrix(
        resume_text,
        job_description
    )

    similarity = cosine_similarity(
        matrix[0:1],
        matrix[1:2]
    )[0][0]

    return (
        round(float(similarity) * 100, 2),
        vectorizer,
        matrix
    )


# ============================================================
# 7. SHARED TF-IDF TERMS
# ============================================================

def extract_shared_terms(
    vectorizer,
    matrix,
    limit=20
):

    feature_names = vectorizer.get_feature_names_out()

    resume_vector = matrix[0].toarray().flatten()

    job_vector = matrix[1].toarray().flatten()

    shared_indices = [
        index
        for index in range(len(feature_names))
        if resume_vector[index] > 0
        and job_vector[index] > 0
    ]

    shared_indices.sort(
        key=lambda index: min(
            resume_vector[index],
            job_vector[index]
        ),
        reverse=True
    )

    return [
        feature_names[index]
        for index in shared_indices[:limit]
    ]


# ============================================================
# 8. UNIQUE TF-IDF TERMS
# ============================================================

def extract_unique_terms(
    vectorizer,
    matrix,
    limit=30
):

    feature_names = vectorizer.get_feature_names_out()

    resume_vector = matrix[0].toarray().flatten()

    job_vector = matrix[1].toarray().flatten()

    resume_only = [
        feature_names[index]
        for index in range(len(feature_names))
        if resume_vector[index] > 0
        and job_vector[index] == 0
    ]

    job_only = [
        feature_names[index]
        for index in range(len(feature_names))
        if job_vector[index] > 0
        and resume_vector[index] == 0
    ]

    return {

        "resume_only_terms": sorted(
            resume_only,
            key=lambda term: term.casefold()
        )[:limit],

        "job_only_terms": sorted(
            job_only,
            key=lambda term: term.casefold()
        )[:limit]

    }


# ============================================================
# 9. SKILL OVERLAP ANALYSIS
# ============================================================

def analyze_skill_overlap(
    resume_skills,
    job_skills
):

    if not isinstance(resume_skills, dict):
        resume_skills = {}

    if not isinstance(job_skills, dict):
        job_skills = {}

    resume_map = {}

    for category, skills in resume_skills.items():

        if isinstance(skills, str):
            skills = [skills]

        for skill in skills:

            normalized = str(skill).strip().casefold()

            if normalized:
                resume_map[normalized] = {
                    "skill": str(skill).strip(),
                    "category": category
                }

    matched = []
    missing = []

    for category, skills in job_skills.items():

        if isinstance(skills, str):
            skills = [skills]

        for skill in skills:

            normalized = str(skill).strip().casefold()

            if not normalized:
                continue

            if normalized in resume_map:

                matched.append({
                    "skill": str(skill).strip(),
                    "category": category
                })

            else:

                missing.append({
                    "skill": str(skill).strip(),
                    "category": category
                })

    total = len(matched) + len(missing)

    coverage = (
        len(matched) / total * 100
        if total else None
    )

    return {

        "matched_skills": matched,

        "missing_skills": missing,

        "matched_count": len(matched),

        "missing_count": len(missing),

        "total_job_skills": total,

        "skill_coverage": (
            round(coverage, 2)
            if coverage is not None
            else None
        )

    }


# ============================================================
# 10. SIMILARITY INTERPRETATION
# ============================================================

def interpret_similarity(score):

    if score is None:
        return "Insufficient Data"

    if score >= 70:
        return "High Textual Similarity"

    elif score >= 50:
        return "Moderate Textual Similarity"

    elif score >= 30:
        return "Low Textual Similarity"

    return "Very Low Textual Similarity"


# ============================================================
# 11. MAIN SIMILARITY CALCULATION
# ============================================================

def calculate_similarity(
    resume_text,
    job_description,
    return_details=False,
    resume_skills=None,
    job_skills=None
):

    resume_text = normalize_text(resume_text)

    job_description = normalize_text(job_description)

    # Handle empty documents

    if not resume_text or not job_description:

        result = {

            "similarity_score": None,

            "similarity_level": "Insufficient Data",

            "shared_terms": [],

            "resume_only_terms": [],

            "job_only_terms": [],

            "resume_vocabulary_size": len(
                tokenize_text(resume_text)
            ),

            "job_vocabulary_size": len(
                tokenize_text(job_description)
            ),

            "shared_vocabulary_size": 0,

            "vocabulary_overlap_percentage": 0.0,

            "job_vocabulary_coverage": 0.0,

            "skill_analysis": None,

            "status": "insufficient_text"

        }

        return result if return_details else None

    # TF-IDF calculation

    try:

        similarity_score, vectorizer, matrix = (
            calculate_tfidf_similarity(
                resume_text,
                job_description
            )
        )

    except ValueError:

        result = {

            "similarity_score": None,

            "similarity_level": "Insufficient Data",

            "shared_terms": [],

            "resume_only_terms": [],

            "job_only_terms": [],

            "resume_vocabulary_size": len(
                tokenize_text(resume_text)
            ),

            "job_vocabulary_size": len(
                tokenize_text(job_description)
            ),

            "shared_vocabulary_size": 0,

            "vocabulary_overlap_percentage": 0.0,

            "job_vocabulary_coverage": 0.0,

            "skill_analysis": None,

            "status": "no_meaningful_vocabulary"

        }

        return result if return_details else None

    # Preserve original function behaviour

    if not return_details:

        return similarity_score

    # Detailed TF-IDF analysis

    vocabulary_analysis = analyze_vocabulary_overlap(
        resume_text,
        job_description
    )

    shared_terms = extract_shared_terms(
        vectorizer,
        matrix
    )

    unique_terms = extract_unique_terms(
        vectorizer,
        matrix
    )

    # Optional skill analysis

    skill_analysis = None

    if resume_skills is not None and job_skills is not None:

        skill_analysis = analyze_skill_overlap(
            resume_skills,
            job_skills
        )

    # Final report

    return {

        "similarity_score": similarity_score,

        "similarity_level": interpret_similarity(
            similarity_score
        ),

        "shared_terms": shared_terms,

        "resume_only_terms": unique_terms[
            "resume_only_terms"
        ],

        "job_only_terms": unique_terms[
            "job_only_terms"
        ],

        "resume_vocabulary_size": vocabulary_analysis[
            "resume_vocabulary_size"
        ],

        "job_vocabulary_size": vocabulary_analysis[
            "job_vocabulary_size"
        ],

        "shared_vocabulary_size": vocabulary_analysis[
            "shared_vocabulary_size"
        ],

        "vocabulary_overlap_percentage": vocabulary_analysis[
            "vocabulary_overlap_percentage"
        ],

        "job_vocabulary_coverage": vocabulary_analysis[
            "job_vocabulary_coverage"
        ],

        "skill_analysis": skill_analysis,

        "status": "success"

    }
