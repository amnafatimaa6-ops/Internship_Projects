
# ============================================================
# AI RESUME SKILL EXTRACTOR
# MODULE: TEXT PREPROCESSING & CANDIDATE INFORMATION
# VERSION: 3.0
# ============================================================

import re
import unicodedata

from typing import List, Dict


# ============================================================
# 1. TEXT NORMALIZATION
# ============================================================

def clean_text(text: str) -> str:

    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    replacements = {
        "\u2019": "'",
        "\u2018": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2013": "-",
        "\u2014": "-",
        "\u2022": "\n",
        "\u25cf": "\n",
        "\u25aa": "\n",
        "\u2023": "\n",
        "\u00a0": " ",
        "\u200b": "",
        "\ufeff": ""
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = "".join(
        char for char in text
        if char.isprintable() or char in "\n\t"
    )

    text = text.replace("\t", " ")

    text = re.sub(
        r"[^\w\s+#.&%/@:'()\-]",
        " ",
        text,
        flags=re.UNICODE
    )

    text = re.sub(r"[ ]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip().lower()


# ============================================================
# 2. EMAIL EXTRACTION
# ============================================================

def extract_emails(text: str) -> List[str]:

    if not isinstance(text, str):
        return []

    pattern = (
        r"\b[A-Za-z0-9._%+-]+@"
        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    )

    matches = re.findall(pattern, text)

    return list(dict.fromkeys(
        email.lower() for email in matches
    ))


# ============================================================
# 3. URL EXTRACTION
# ============================================================

URL_PATTERN = re.compile(
    r"""
    (?<![\w@])
    (?:
        https?://[^\s<>"']+
        |
        www\.[^\s<>"']+
        |
        (?:
            linkedin\.com
            |github\.com
            |gitlab\.com
            |bitbucket\.org
            |medium\.com
            |behance\.net
            |dribbble\.com
            |kaggle\.com
            |huggingface\.co
            |stackoverflow\.com
            |portfolio\.[a-z]{2,}
        )
        (?:/[^\s<>"']*)?
        |
        (?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}
        (?:/[^\s<>"']*)?
    )
    """,
    re.IGNORECASE | re.VERBOSE
)


def extract_urls(text: str) -> List[str]:

    if not isinstance(text, str):
        return []

    matches = URL_PATTERN.findall(text)

    urls = []

    for url in matches:

        url = url.strip()
        url = url.rstrip(".,;:!?)]}")

        if not url or "@" in url:
            continue

        if not re.match(r"^https?://", url, re.I):
            url = "https://" + url

        if url not in urls:
            urls.append(url)

    return urls


# ============================================================
# 4. URL CATEGORIZATION
# ============================================================

def categorize_urls(urls: List[str]) -> Dict[str, List[str]]:

    categories = {
        "linkedin": [],
        "github": [],
        "gitlab": [],
        "kaggle": [],
        "huggingface": [],
        "portfolio": [],
        "other": []
    }

    for url in urls:

        domain = url.lower()

        if "linkedin.com" in domain:
            category = "linkedin"

        elif "github.com" in domain:
            category = "github"

        elif "gitlab.com" in domain:
            category = "gitlab"

        elif "kaggle.com" in domain:
            category = "kaggle"

        elif "huggingface.co" in domain:
            category = "huggingface"

        elif any(
            word in domain
            for word in ["portfolio", "behance", "dribbble"]
        ):
            category = "portfolio"

        else:
            category = "other"

        categories[category].append(url)

    return {
        key: value
        for key, value in categories.items()
        if value
    }


# ============================================================
# 5. PHONE NUMBER EXTRACTION
# ============================================================

def extract_phone_numbers(text: str) -> List[str]:

    if not isinstance(text, str):
        return []

    pattern = (
        r"(?<!\w)"
        r"(?:\+?\d{1,3}[\s.-]?)?"
        r"(?:\(?\d{2,5}\)?[\s.-]?)?"
        r"\d{3,5}[\s.-]?\d{3,5}"
        r"(?!\w)"
    )

    matches = re.findall(pattern, text)

    results = []

    for number in matches:

        number = number.strip()
        digits = re.sub(r"\D", "", number)

        if 7 <= len(digits) <= 15:

            if number not in results:
                results.append(number)

    return results


# ============================================================
# 6. CANDIDATE NAME EXTRACTION
# ============================================================

def extract_candidate_name(text: str) -> str:

    if not isinstance(text, str):
        return "Not provided"

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    ignored = {
        "resume",
        "curriculum vitae",
        "cv",
        "profile",
        "personal information",
        "contact information",
        "professional summary",
        "career objective",
        "about me"
    }

    for line in lines[:12]:

        candidate = re.sub(
            r"^(name|candidate name)\s*[:\-]\s*",
            "",
            line,
            flags=re.I
        ).strip()

        candidate = candidate.strip(" |:-")

        if not candidate:
            continue

        if candidate.lower() in ignored:
            continue

        if "@" in candidate:
            continue

        if re.search(r"https?://|www\.", candidate, re.I):
            continue

        if re.search(r"\d", candidate):
            continue

        if len(candidate.split()) > 5:
            continue

        if not re.fullmatch(
            r"[A-Za-z][A-Za-z .'-]*",
            candidate
        ):
            continue

        return candidate

    return "Not provided"


# ============================================================
# 7. DATE EXTRACTION
# ============================================================

def extract_dates(text: str) -> List[str]:

    if not isinstance(text, str):
        return []

    pattern = (
        r"\b(?:"
        r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
        r"|"
        r"\d{1,2}[/-]\d{4}"
        r"|"
        r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)"
        r"[a-z]*\.?[\s-]+\d{4}"
        r"|"
        r"present|current|ongoing"
        r"|"
        r"\d{4}"
        r")\b"
    )

    return list(dict.fromkeys(
        re.findall(pattern, text, re.I)
    ))


# ============================================================
# 8. RESUME SECTION DETECTION
# ============================================================

SECTION_PATTERNS = {

    "contact": [
        "contact",
        "contact information",
        "personal details",
        "personal information"
    ],

    "summary": [
        "professional summary",
        "profile",
        "career objective",
        "objective",
        "summary",
        "about me"
    ],

    "experience": [
        "work experience",
        "professional experience",
        "employment history",
        "experience"
    ],

    "education": [
        "education",
        "academic background",
        "academic qualifications"
    ],

    "skills": [
        "technical skills",
        "core competencies",
        "professional skills",
        "skills",
        "key skills"
    ],

    "projects": [
        "projects",
        "academic projects",
        "personal projects",
        "project experience",
        "selected projects",
        "key projects"
    ],

    "certifications": [
        "certifications",
        "certificates",
        "licenses and certifications"
    ],

    "training": [
        "training",
        "professional development",
        "courses",
        "workshops"
    ],

    "languages": [
        "languages",
        "language proficiency"
    ],

    "achievements": [
        "achievements",
        "awards",
        "honors",
        "honours",
        "accomplishments"
    ],

    "publications": [
        "publications",
        "research publications",
        "published research"
    ],

    "volunteering": [
        "volunteering",
        "volunteer experience",
        "community service"
    ],

    "customer_segments": [
        "customer segments",
        "customer segmentation",
        "target audience",
        "target customers",
        "client segments"
    ],

    "references": [
        "references",
        "professional references"
    ]
}


def normalize_heading(line: str) -> str:

    heading = line.strip().lower()

    heading = re.sub(
        r"^[#*\-\s]+|[#*\-\s]+$",
        "",
        heading
    )

    return re.sub(r"[:|]+$", "", heading).strip()


def detect_sections(text: str) -> Dict[str, List[str]]:

    if not isinstance(text, str):
        return {}

    detected = {}

    for line in text.splitlines():

        heading = normalize_heading(line)

        for section, aliases in SECTION_PATTERNS.items():

            if heading in aliases:

                detected.setdefault(section, [])

                if line.strip() not in detected[section]:
                    detected[section].append(line.strip())

    return detected


# ============================================================
# 9. SECTION CONTENT EXTRACTION
# ============================================================

def extract_section_content(
    text: str,
    target_section: str
) -> str:

    if not isinstance(text, str):
        return ""

    aliases = SECTION_PATTERNS.get(target_section, [])

    if not aliases:
        return ""

    lines = text.splitlines()

    collecting = False
    collected = []

    for line in lines:

        heading = normalize_heading(line)

        matched_section = None

        for section, section_aliases in SECTION_PATTERNS.items():

            if heading in section_aliases:
                matched_section = section
                break

        if matched_section:

            if collecting:
                break

            if matched_section == target_section:
                collecting = True

            continue

        if collecting:
            collected.append(line)

    return "\n".join(collected).strip()


# ============================================================
# 10. PROJECT EXTRACTION
# ============================================================

PROJECT_TECH_PATTERN = re.compile(
    r"\b(?:Python|Java|C\+\+|JavaScript|TypeScript|"
    r"TensorFlow|PyTorch|Scikit-learn|Pandas|NumPy|"
    r"SQL|MySQL|PostgreSQL|MongoDB|"
    r"Streamlit|FastAPI|Flask|Django|"
    r"React|Node\.js|Docker|Git|GitHub|"
    r"AWS|Azure|GCP|Power BI|Tableau|"
    r"Matplotlib|Seaborn|OpenCV|Keras|"
    r"Machine Learning|Deep Learning|NLP|"
    r"Artificial Intelligence|RAG|LangChain)\b",
    re.I
)


def extract_projects(text: str) -> List[Dict]:

    if not isinstance(text, str):
        return []

    project_text = extract_section_content(
        text,
        "projects"
    )

    if not project_text:
        return []

    lines = [
        line.strip()
        for line in project_text.splitlines()
        if line.strip()
    ]

    projects = []
    current_project = None

    def save_project():

        nonlocal current_project

        if current_project:

            description = " ".join(
                current_project.pop("_lines")
            ).strip()

            current_project["description"] = description

            technologies = PROJECT_TECH_PATTERN.findall(
                current_project["name"] + " " + description
            )

            current_project["technologies"] = list(
                dict.fromkeys(technologies)
            )

            current_project["urls"] = extract_urls(
                current_project["name"] + " " + description
            )

            if description or current_project["name"]:
                projects.append(current_project)

            current_project = None

    for line in lines:

        clean_line = re.sub(
            r"^[•*\-\u2022\d.)\s]+",
            "",
            line
        ).strip()

        if not clean_line:
            continue

        # A likely project title:
        # Short standalone line, not a URL or a long description.
        is_title = (
            len(clean_line.split()) <= 12
            and len(clean_line) <= 100
            and not clean_line.endswith((".", ",", ";"))
            and not re.match(
                r"^(description|technologies|tools used|"
                r"role|responsibilities)\s*:",
                clean_line,
                re.I
            )
        )

        if is_title:

            save_project()

            current_project = {
                "name": clean_line,
                "_lines": []
            }

        elif current_project:

            current_project["_lines"].append(clean_line)

        else:

            current_project = {
                "name": "Project",
                "_lines": [clean_line]
            }

    save_project()

    return projects


# ============================================================
# 11. COMPLETE CANDIDATE PROFILE
# ============================================================

def extract_candidate_profile(text: str) -> Dict:

    if not isinstance(text, str):
        return {}

    emails = extract_emails(text)
    phones = extract_phone_numbers(text)
    urls = extract_urls(text)

    return {

        "name": extract_candidate_name(text),

        "emails": emails,

        "primary_email": (
            emails[0] if emails else "Not provided"
        ),

        "phone_numbers": phones,

        "primary_phone": (
            phones[0] if phones else "Not provided"
        ),

        "urls": urls,

        "url_categories": categorize_urls(urls),

        "projects": extract_projects(text),

        "project_count": len(extract_projects(text))
    }


# ============================================================
# 12. TEXT STATISTICS
# ============================================================

def get_text_statistics(text: str) -> Dict[str, int]:

    if not isinstance(text, str):

        return {
            "character_count": 0,
            "word_count": 0,
            "line_count": 0,
            "sentence_count": 0,
            "paragraph_count": 0
        }

    words = re.findall(
        r"\b[\w+#.-]+\b",
        text
    )

    return {

        "character_count": len(text),

        "word_count": len(words),

        "line_count": len(text.splitlines()),

        "sentence_count": len(
            re.findall(r"[.!?]+", text)
        ),

        "paragraph_count": len(
            [p for p in text.split("\n\n") if p.strip()]
        )
    }


# ============================================================
# 13. COMPLETE DOCUMENT METADATA
# ============================================================

def extract_document_metadata(text: str) -> Dict:

    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    return {

        "emails": extract_emails(text),

        "urls": extract_urls(text),

        "url_categories": categorize_urls(
            extract_urls(text)
        ),

        "dates": extract_dates(text),

        "phone_numbers": extract_phone_numbers(text),

        "candidate": extract_candidate_profile(text),

        "sections": detect_sections(text),

        "statistics": get_text_statistics(text)
    }


# ============================================================
# 14. MAIN PREPROCESSING PIPELINE
# ============================================================

def preprocess_text(text: str) -> str:

    return clean_text(text)


# ============================================================
# 15. COMPLETE PREPROCESSING OUTPUT
# ============================================================

def preprocess_resume(text: str) -> Dict:

    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    cleaned_text = preprocess_text(text)

    metadata = extract_document_metadata(text)

    return {

        "cleaned_text": cleaned_text,

        "metadata": metadata,

        "candidate": metadata["candidate"]
    }


# ============================================================
# 16. TESTING
# ============================================================

if __name__ == "__main__":

    sample_text = """

    HAMZA RAHMAN

    Email: hamza.rahman@example.com
    Phone: +92 300 111 1111

    LinkedIn: linkedin.com/in/hamza-rahman
    GitHub: github.com/hamzarahman
    Portfolio: www.hamzarahman.com

    EDUCATION

    Bachelor of Data Science
    2022 - 2026

    SKILLS

    Python, SQL, Machine Learning,
    TensorFlow, Data Visualization

    PROJECTS

    Resume AI Skill Extractor

    Developed a resume analysis system using Python,
    Streamlit, NLP and Scikit-learn.

    GitHub: github.com/hamzarahman/resume-ai

    Customer Segmentation System

    Built a customer segmentation model using
    Python, Pandas and Machine Learning.

    EXPERIENCE

    Junior Data Analyst

    ACHIEVEMENTS

    Completed multiple AI projects.

    LANGUAGES

    English, Urdu

    """

    results = preprocess_resume(sample_text)

    print("\nCLEANED TEXT")
    print("=" * 50)
    print(results["cleaned_text"])

    print("\nCANDIDATE PROFILE")
    print("=" * 50)

    for key, value in results["candidate"].items():
        print(f"\n{key.upper()}:")
        print(value)

    print("\nDOCUMENT METADATA")
    print("=" * 50)

    for key, value in results["metadata"].items():
        print(f"\n{key.upper()}:")
        print(value)
