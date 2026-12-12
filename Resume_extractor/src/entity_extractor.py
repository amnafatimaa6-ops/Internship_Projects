
# ============================================================
# AI RESUME SKILL EXTRACTOR
# MODULE: ENTITY EXTRACTION ENGINE
# VERSION 5.0
# ============================================================

import re
from typing import Dict, List, Optional


# ============================================================
# 1. INPUT VALIDATION AND HELPERS
# ============================================================

def validate_text(text: str) -> None:
    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")


def _unique(values):
    result = []
    seen = set()

    for value in values:

        if value is None:
            continue

        value = str(value).strip()

        if value and value.casefold() not in seen:
            result.append(value)
            seen.add(value.casefold())

    return result


def _clean_line(line: str) -> str:
    line = re.sub(r"^[\s•●▪◦\-\*]+", "", line)
    return line.strip()


def _normalize_heading(line: str) -> str:
    line = line.casefold().strip()
    line = re.sub(r"[\[\]():|]+", " ", line)
    line = re.sub(r"[^a-z0-9 ]", "", line)

    return re.sub(r"\s+", " ", line).strip()


# ============================================================
# 2. RESUME SECTION DATABASE
# ============================================================

SECTION_ALIASES = {

    "contact": [
        "contact", "contact information",
        "personal details", "personal information"
    ],

    "summary": [
        "summary", "professional summary", "profile",
        "professional profile", "career objective",
        "objective", "about me", "personal statement"
    ],

    "education": [
        "education", "academic background",
        "educational background", "academic qualifications",
        "education and qualifications"
    ],

    "experience": [
        "experience", "work experience",
        "professional experience", "employment history",
        "career history", "professional history",
        "work history"
    ],

    "training": [
        "training", "courses", "coursework",
        "professional development", "workshops",
        "training and development"
    ],

    "certifications": [
        "certifications", "certificates",
        "professional certifications", "licenses",
        "licences", "certifications and licenses"
    ],

    "projects": [
        "projects", "personal projects",
        "academic projects", "technical projects",
        "project experience"
    ],

    "achievements": [
        "achievements", "accomplishments",
        "key achievements", "professional achievements",
        "key accomplishments"
    ],

    "languages": [
        "languages", "language proficiency",
        "language skills", "languages known",
        "linguistic skills"
    ],

    "publications": [
        "publications", "research publications",
        "published research", "selected publications",
        "papers and publications"
    ],

    "volunteering": [
        "volunteering", "volunteer experience",
        "community involvement", "voluntary work",
        "volunteer work", "community service"
    ],

    "awards": [
        "awards", "honours", "honors",
        "recognition", "awards and honours",
        "awards and honors", "honours and awards"
    ],

    "skills": [
        "skills", "technical skills",
        "professional skills", "core competencies",
        "key skills", "areas of expertise"
    ]
}


OTHER_HEADINGS = {
    "references",
    "interests",
    "hobbies",
    "additional information",
    "additional details",
    "references available upon request"
}


HEADING_LOOKUP = {}

for section, aliases in SECTION_ALIASES.items():
    for alias in aliases:
        HEADING_LOOKUP[_normalize_heading(alias)] = section


def _identify_heading(line: str):
    """
    Detect section headings with or without inline content.
    """

    cleaned = _clean_line(line)

    if not cleaned:
        return None, ""

    normalized = _normalize_heading(cleaned)

    if normalized in HEADING_LOOKUP:
        return HEADING_LOOKUP[normalized], ""

    if normalized in OTHER_HEADINGS:
        return "other", ""

    for alias, section in HEADING_LOOKUP.items():

        pattern = (
            r"^\s*" + re.escape(alias) +
            r"\s*[:\-–—]\s*(.+)$"
        )

        match = re.match(pattern, cleaned, re.I)

        if match:
            return section, match.group(1).strip()

    # Other uppercase headings stop the previous section.
    raw = line.strip()

    if (
        len(raw) >= 3
        and raw.upper() == raw
        and re.search(r"[A-Z]", raw)
        and len(raw.split()) <= 7
    ):
        return "other", ""

    return None, ""


def extract_sections(text: str) -> Dict[str, List[str]]:
    validate_text(text)

    sections = {
        name: [] for name in SECTION_ALIASES
    }

    current_section = None

    for raw_line in text.splitlines():

        line = _clean_line(raw_line)

        if not line:
            continue

        matched_section, inline_content = _identify_heading(
            raw_line
        )

        if matched_section:

            if matched_section == "other":
                current_section = None
                continue

            current_section = matched_section

            if inline_content:
                sections[current_section].append(
                    _clean_line(inline_content)
                )

            continue

        if current_section:
            sections[current_section].append(line)

    return {
        key: _unique(value)
        for key, value in sections.items()
    }


# ============================================================
# 3. CANDIDATE NAME EXTRACTION
# ============================================================

def extract_candidate_name(text: str) -> Optional[str]:
    """
    Extract a likely candidate name from the opening lines.

    This is a heuristic, not guaranteed identity verification.
    """

    validate_text(text)

    lines = [
        _clean_line(line)
        for line in text.splitlines()
        if _clean_line(line)
    ]

    ignored = {
        "resume", "curriculum vitae", "cv",
        "professional resume", "personal profile"
    }

    for line in lines[:8]:

        normalized = line.casefold().strip()

        if normalized in ignored:
            continue

        if len(line) > 60:
            continue

        if "@" in line:
            continue

        if re.search(r"https?://|www\.", line, re.I):
            continue

        if re.search(r"\d", line):
            continue

        if re.search(
            r"\b(engineer|developer|analyst|manager|"
            r"student|scientist|designer|consultant)\b",
            line,
            re.I
        ):
            continue

        heading, _ = _identify_heading(line)

        if heading:
            continue

        words = re.findall(r"[A-Za-z][A-Za-z'.-]*", line)

        if 2 <= len(words) <= 4:
            return line

    return None


# ============================================================
# 4. EDUCATION DATABASE
# ============================================================

EDUCATION_PATTERNS = {

    "doctoral": [
        r"\bph\.?\s*d\.?\b",
        r"\bdoctorate\b",
        r"\bdoctoral degree\b",
        r"\bdoctor of philosophy\b"
    ],

    "masters": [
        r"\bmaster(?:'s)?(?: degree)?\b",
        r"\bm\.?\s*sc\.?\b",
        r"\bm\.?\s*a\.?\b",
        r"\bm\.?\s*b\.?\s*a\.?\b",
        r"\bm\.?\s*tech\b",
        r"\bm\.?\s*eng\b",
        r"\bm\.?\s*phil\b",
        r"\bm\.?\s*c\.?\s*s\.?\b",
        r"\bm\.?\s*s\.?\b"
    ],

    "bachelors": [
        r"\bbachelor(?:'s)?(?: degree)?\b",
        r"\bb\.?\s*sc\.?\b",
        r"\bb\.?\s*a\.?\b",
        r"\bb\.?\s*tech\b",
        r"\bb\.?\s*eng\b",
        r"\bb\.?\s*c\.?\s*s\.?\b",
        r"\bb\.?\s*s\.?\b",
        r"\bb\.?\s*e\.?\b",
        r"\bb\.?\s*b\.?\s*a\.?\b"
    ],

    "associate_degree": [
        r"\bassociate(?:'s)? degree\b"
    ],

    "diploma": [
        r"\bdiploma\b",
        r"\bhnd\b",
        r"\bhigher national diploma\b"
    ],

    "school_education": [
        r"\bmatric(?:ulation)?\b",
        r"\bintermediate\b",
        r"\bhigh school\b",
        r"\bsecondary school\b",
        r"\bhigher secondary\b",
        r"\ba[- ]levels?\b",
        r"\bo[- ]levels?\b",
        r"\bgrade\s*(?:10|11|12)\b",
        r"\bssc\b",
        r"\bhssc\b"
    ]
}


def extract_education(text: str) -> List[str]:
    validate_text(text)

    return [
        level
        for level, patterns in EDUCATION_PATTERNS.items()
        if any(
            re.search(pattern, text, re.I)
            for pattern in patterns
        )
    ]


def extract_education_details(text: str) -> List[str]:
    sections = extract_sections(text)

    lines = list(sections["education"])

    patterns = [
        pattern
        for group in EDUCATION_PATTERNS.values()
        for pattern in group
    ]

    for line in text.splitlines():

        cleaned = _clean_line(line)

        if any(
            re.search(pattern, cleaned, re.I)
            for pattern in patterns
        ):
            lines.append(cleaned)

    return _unique(lines)


EDUCATION_SUBJECTS = [
    "computer science", "computer engineering",
    "software engineering", "artificial intelligence",
    "data science", "data analytics",
    "information technology", "information systems",
    "mathematics", "applied mathematics",
    "physics", "astrophysics", "engineering",
    "electrical engineering", "mechanical engineering",
    "civil engineering", "chemical engineering",
    "aerospace engineering", "business administration",
    "accounting", "finance", "economics",
    "biology", "biotechnology", "chemistry",
    "medicine", "nursing", "pharmacy",
    "psychology", "sociology", "law", "education"
]


def extract_education_subjects(text: str) -> List[str]:

    subjects = []

    for line in extract_education_details(text):

        for subject in EDUCATION_SUBJECTS:

            if re.search(
                r"(?<!\w)" + re.escape(subject) + r"(?!\w)",
                line,
                re.I
            ):
                subjects.append(subject)

    return _unique(subjects)


def extract_education_records(text: str) -> List[Dict]:

    records = []

    for line in extract_education_details(text):

        levels = [
            level
            for level, patterns in EDUCATION_PATTERNS.items()
            if any(
                re.search(pattern, line, re.I)
                for pattern in patterns
            )
        ]

        subjects = [
            subject
            for subject in EDUCATION_SUBJECTS
            if re.search(
                r"(?<!\w)" + re.escape(subject) + r"(?!\w)",
                line,
                re.I
            )
        ]

        records.append({

            "qualification": line,

            "qualification_levels": levels,

            "subjects": subjects
        })

    return records


# ============================================================
# 5. EXPERIENCE EXTRACTION
# ============================================================

EXPERIENCE_PATTERNS = [

    r"\b(\d+(?:\.\d+)?)\+?\s*years?\s+of\s+experience\b",

    r"\b(\d+(?:\.\d+)?)\+?\s*years?\s+experience\b",

    r"\bexperience\s+of\s+(\d+(?:\.\d+)?)\+?\s*years?\b",

    r"\b(\d+(?:\.\d+)?)\+?\s*yrs?\s+of\s+experience\b",

    r"\bworked\s+for\s+(\d+(?:\.\d+)?)\s+years?\b"
]


def extract_experience(text: str) -> List[str]:
    validate_text(text)

    years = []

    for pattern in EXPERIENCE_PATTERNS:
        years.extend(re.findall(pattern, text, re.I))

    return _unique(years)


def extract_experience_years(text: str) -> List[str]:
    return extract_experience(text)


def extract_total_experience(text: str) -> Optional[float]:

    values = extract_experience(text)

    numbers = [float(value) for value in values]

    return max(numbers) if numbers else None


def extract_experience_details(text: str) -> List[str]:
    return extract_sections(text)["experience"]


def extract_work_experience_records(text: str) -> List[Dict]:
    """
    Preserve experience section lines as simple records.
    Does not invent employer names or job titles.
    """

    return [
        {"description": line}
        for line in extract_experience_details(text)
    ]


# ============================================================
# 6. EMPLOYMENT DATES
# ============================================================

MONTH_PATTERN = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|"
    r"apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
    r"aug(?:ust)?|sep(?:t(?:ember)?)?|"
    r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
)

# Restrict standalone years to plausible modern resume dates.
YEAR_PATTERN = r"(?:19\d{2}|20\d{2})"

DATE_VALUE = (
    rf"(?:{MONTH_PATTERN}\.?\s+{YEAR_PATTERN}"
    rf"|\d{{1,2}}/{YEAR_PATTERN}"
    rf"|{YEAR_PATTERN})"
)

DATE_END = (
    rf"(?:{DATE_VALUE}|present|current|now|ongoing)"
)

DATE_RANGE_PATTERN = re.compile(
    rf"\b({DATE_VALUE})\s*[-–—]\s*({DATE_END})\b",
    re.I
)

SINGLE_DATE_PATTERN = re.compile(
    rf"\b{DATE_VALUE}\b",
    re.I
)


def extract_employment_dates(text: str) -> List[str]:
    validate_text(text)

    dates = []

    for line in text.splitlines():

        for match in DATE_RANGE_PATTERN.finditer(line):
            dates.append(match.group(0))

    if not dates:

        for line in text.splitlines():
            dates.extend(SINGLE_DATE_PATTERN.findall(line))

    return _unique(dates)


def extract_employment_periods(text: str) -> List[Dict[str, str]]:

    periods = []

    for line in text.splitlines():

        cleaned = _clean_line(line)

        for match in DATE_RANGE_PATTERN.finditer(cleaned):

            periods.append({

                "start_date": match.group(1),

                "end_date": match.group(2),

                "source_line": cleaned
            })

    return periods


# ============================================================
# 7. TRAINING AND CERTIFICATIONS
# ============================================================

TRAINING_KEYWORDS = [
    "internship", "training", "bootcamp",
    "course", "workshop", "programme",
    "program", "fellowship", "apprenticeship",
    "mentorship", "seminar", "masterclass"
]


def extract_training(text: str) -> List[str]:

    sections = extract_sections(text)

    training = list(sections["training"])

    for line in text.splitlines():

        cleaned = _clean_line(line)

        if re.search(
            r"\b(?:certification|certificate|certified)\b",
            cleaned,
            re.I
        ):
            continue

        if any(
            re.search(
                r"(?<!\w)" + re.escape(keyword) + r"(?!\w)",
                cleaned,
                re.I
            )
            for keyword in TRAINING_KEYWORDS
        ):
            training.append(cleaned)

    return _unique(training)


CERTIFICATION_PATTERN = re.compile(
    r"\b(?:certified\b|certification\b|"
    r"certificate\s+(?:in|of)\b|"
    r"professional\s+certificate\b|"
    r"licensed\s+\w+)",
    re.I
)


def extract_certifications(text: str) -> List[str]:

    sections = extract_sections(text)

    certifications = list(sections["certifications"])

    for line in text.splitlines():

        cleaned = _clean_line(line)

        if CERTIFICATION_PATTERN.search(cleaned):
            certifications.append(cleaned)

    return _unique(certifications)


# ============================================================
# 8. PROFESSIONAL INFORMATION
# ============================================================

def extract_projects(text: str) -> List[str]:
    return extract_sections(text)["projects"]


def extract_project_records(text: str) -> List[Dict]:
    """
    Return project section entries without inventing details.

    Each line is retained as a source entry. More advanced
    project grouping belongs in the project parser.
    """

    return [
        {
            "name": line,
            "description": "",
            "technologies": [],
            "url": None
        }
        for line in extract_projects(text)
    ]


def extract_achievements(text: str) -> List[str]:
    return extract_sections(text)["achievements"]


def extract_languages(text: str) -> List[str]:
    return extract_sections(text)["languages"]


def extract_publications(text: str) -> List[str]:
    return extract_sections(text)["publications"]


def extract_volunteering(text: str) -> List[str]:
    return extract_sections(text)["volunteering"]


def extract_awards(text: str) -> List[str]:
    return extract_sections(text)["awards"]


# ============================================================
# 9. CONTACT INFORMATION
# ============================================================

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)


URL_PATTERN = re.compile(
    r"""
    (?<![\w@])
    (?:
        https?://
        |
        www\.
    )
    [^\s<>"']+
    |
    (?<![\w@])
    (?:
        [a-zA-Z0-9-]+\.
    )+
    (?:com|org|net|edu|gov|io|ai|co|uk|pk|dev|app)
    (?:/[^\s<>"']*)?
    """,
    re.I | re.X
)


def extract_emails(text: str) -> List[str]:
    validate_text(text)

    return _unique(EMAIL_PATTERN.findall(text))


def extract_urls(text: str) -> List[str]:
    """
    Extract URLs while avoiding email domains.
    """

    validate_text(text)

    urls = []

    email_spans = [
        match.span()
        for match in EMAIL_PATTERN.finditer(text)
    ]

    for match in URL_PATTERN.finditer(text):

        start, end = match.span()

        # Skip anything inside an email address.
        if any(
            start >= email_start and end <= email_end
            for email_start, email_end in email_spans
        ):
            continue

        url = match.group(0).strip()

        url = url.rstrip(".,;:!?)]}")

        if not url:
            continue

        if not re.match(r"^https?://", url, re.I):
            url = "https://" + url

        urls.append(url)

    return _unique(urls)


def extract_phone_numbers(text: str) -> List[str]:
    validate_text(text)

    candidates = re.findall(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        text
    )

    results = []

    for candidate in candidates:

        digits = re.sub(r"\D", "", candidate)

        if 9 <= len(digits) <= 15:
            results.append(candidate.strip())

    return _unique(results)


def extract_contact_information(text: str) -> Dict[str, List[str]]:
    validate_text(text)

    return {

        "emails": extract_emails(text),

        "phone_numbers": extract_phone_numbers(text),

        "urls": extract_urls(text)
    }


# ============================================================
# 10. MASTER ENTITY EXTRACTION
# ============================================================

def extract_entities(text: str) -> Dict:
    """
    Main entity extraction function.

    Returns candidate information, education, experience,
    projects, contact details and all detected resume sections.
    """

    validate_text(text)

    sections = extract_sections(text)

    contact = extract_contact_information(text)

    candidate_name = extract_candidate_name(text)

    experience = extract_experience(text)

    education_details = extract_education_details(text)

    project_records = extract_project_records(text)

    work_records = extract_work_experience_records(text)

    return {

        # Candidate information

        "candidate_name": candidate_name,

        "emails": contact["emails"],

        "phone_numbers": contact["phone_numbers"],

        "urls": contact["urls"],

        "contact_information": contact,

        # Education

        "education": extract_education(text),

        "education_details": education_details,

        "education_subjects": extract_education_subjects(text),

        "education_records": extract_education_records(text),

        # Experience

        "experience_years": experience,

        "total_experience_years": extract_total_experience(text),

        "experience_details": extract_experience_details(text),

        "work_experience": work_records,

        "employment_dates": extract_employment_dates(text),

        "employment_periods": extract_employment_periods(text),

        # Training and certifications

        "training": extract_training(text),

        "certifications": extract_certifications(text),

        # Projects and professional information

        "projects": extract_projects(text),

        "project_records": project_records,

        "achievements": extract_achievements(text),

        "languages": extract_languages(text),

        "publications": extract_publications(text),

        "volunteering": extract_volunteering(text),

        "awards": extract_awards(text),

        # All detected sections

        "sections": sections
    }


# ============================================================
# 11. TESTING
# ============================================================

if __name__ == "__main__":

    sample_resume = """
    HAMZA RAHMAN

    Email: hamza.rahman@gmail.com
    Phone: +92 300 111 1111
    LinkedIn: https://linkedin.com/in/hamza
    GitHub: github.com/hamza

    PROFESSIONAL SUMMARY
    Junior Data Analyst with experience in Python and SQL.

    EDUCATION
    BS Computer Science
    University of Karachi
    2022 - 2026

    SKILLS
    Python, SQL, Pandas, NumPy

    PROJECTS
    Resume AI Skill Extractor
    Built a resume analysis application using Python and Streamlit.
    GitHub: github.com/hamza/resume-ai

    Customer Segmentation System
    Built a customer segmentation model using Python and Pandas.

    CERTIFICATIONS
    Python for Data Science Certificate

    LANGUAGES
    English, Urdu
    """

    result = extract_entities(sample_resume)

    import pprint

    pprint.pprint(result)
