
# ============================================================
# AI RESUME SKILL EXTRACTOR
# APPLICATION: STREAMLIT DASHBOARD
# VERSION: 4.0
# ============================================================

import streamlit as st
import json
import hashlib

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from docx import Document

from src.entity_extractor import extract_entities
from src.analyzer import analyze_resume
from src.profile_builder import build_candidate_profile


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Resume Skill Extractor",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. SESSION STATE
# ============================================================

SESSION_DEFAULTS = {
    "analysis_result": None,
    "candidate_profile": None,
    "input_fingerprint": None
}

for key, default_value in SESSION_DEFAULTS.items():

    if key not in st.session_state:
        st.session_state[key] = default_value


# ============================================================
# 3. CUSTOM CSS
# ============================================================

st.markdown("""
<style>

.stApp {
    background-color: #0b1020;
    color: #e5e7eb;
}

section[data-testid="stSidebar"] {
    background-color: #111827;
}

h1, h2, h3 {
    color: #c4b5fd;
}

.stButton button {
    background-color: #7c3aed;
    color: white;
    border-radius: 8px;
    border: none;
}

.stButton button:hover {
    background-color: #6d28d9;
    color: white;
}

div[data-testid="stMetric"] {
    background-color: #171f35;
    border: 1px solid #303b58;
    padding: 15px;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 4. DOCUMENT EXTRACTION
# ============================================================

def extract_pdf_text(file):

    reader = PdfReader(BytesIO(file.getvalue()))

    if reader.is_encrypted:
        raise ValueError(
            "Password-protected PDFs are not supported."
        )

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text() or ""

        if page_text.strip():

            pages.append(
                f"\n--- PAGE {page_number} ---\n{page_text}"
            )

    return "\n".join(pages)


def extract_docx_text(file):

    document = Document(BytesIO(file.getvalue()))

    content = []

    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            content.append(paragraph.text.strip())

    for table in document.tables:

        for row in table.rows:

            row_values = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if row_values:
                content.append(" | ".join(row_values))

    for section in document.sections:

        for paragraph in section.header.paragraphs:

            if paragraph.text.strip():
                content.append(paragraph.text.strip())

        for paragraph in section.footer.paragraphs:

            if paragraph.text.strip():
                content.append(paragraph.text.strip())

    return "\n".join(content)


def extract_txt_text(file):

    raw = file.getvalue()

    for encoding in ("utf-8-sig", "utf-8", "cp1252"):

        try:
            return raw.decode(encoding)

        except UnicodeDecodeError:
            continue

    raise ValueError(
        "Unable to decode the uploaded text file."
    )


def extract_resume_text(file):

    extension = Path(file.name).suffix.lower()

    extractors = {
        ".pdf": extract_pdf_text,
        ".docx": extract_docx_text,
        ".txt": extract_txt_text
    }

    extractor = extractors.get(extension)

    if extractor is None:
        raise ValueError("Unsupported document format.")

    return extractor(file)


# ============================================================
# 5. GENERAL HELPERS
# ============================================================

def is_empty(value):

    if value is None:
        return True

    if isinstance(value, str):
        return not value.strip()

    if isinstance(value, (dict, list, tuple, set)):
        return len(value) == 0

    return False


def first_available(*values):

    for value in values:

        if not is_empty(value):
            return value

    return None


def flatten_values(value):
    """
    Flatten nested skill lists and category dictionaries.

    Structured records are converted to readable text only
    when this helper is used for skill-list display.
    """

    if value is None:
        return []

    if isinstance(value, dict):

        result = []

        for item in value.values():
            result.extend(flatten_values(item))

        return result

    if isinstance(value, (list, tuple, set)):

        result = []

        for item in value:
            result.extend(flatten_values(item))

        return result

    if isinstance(value, (str, int, float)):

        text = str(value).strip()

        return [text] if text else []

    return []


def unique_values(values):

    result = []
    seen = set()

    for value in values:

        if not isinstance(value, str):
            value = str(value)

        value = value.strip()

        if not value:
            continue

        key = value.casefold()

        if key not in seen:
            result.append(value)
            seen.add(key)

    return result


def display_value(value):
    """
    Safely display strings, lists and nested dictionaries.
    """

    if is_empty(value):
        st.info("Not detected.")
        return

    if isinstance(value, dict):

        for key, item in value.items():

            st.markdown(
                f"**{str(key).replace('_', ' ').title()}**"
            )

            display_value(item)

        return

    if isinstance(value, (list, tuple, set)):

        values = list(value)

        if not values:
            st.info("Not detected.")
            return

        for item in values:

            if isinstance(item, (dict, list, tuple, set)):
                st.json(item)

            else:
                st.markdown(f"- {item}")

        return

    st.write(value)


def format_percentage(value):

    try:

        if value is None or isinstance(value, bool):
            return "N/A"

        return f"{float(value):.2f}%"

    except (TypeError, ValueError):
        return "N/A"


def get_score(value):

    try:

        if value is None or isinstance(value, bool):
            return 0.0

        return float(value)

    except (TypeError, ValueError):
        return 0.0


def get_fingerprint(resume_text, job_description):

    combined = resume_text + "\0" + job_description

    return hashlib.sha256(
        combined.encode("utf-8")
    ).hexdigest()


# ============================================================
# 6. ENTITY MERGING
# ============================================================

def merge_data(primary, secondary):
    """
    Merge dictionaries recursively.

    Existing analyzer information takes priority.
    Missing information is filled from direct extraction.
    """

    if isinstance(primary, dict) and isinstance(secondary, dict):

        merged = dict(primary)

        for key, secondary_value in secondary.items():

            if key not in merged:
                merged[key] = secondary_value

            else:
                merged[key] = merge_data(
                    merged[key],
                    secondary_value
                )

        return merged

    if isinstance(primary, list) and isinstance(secondary, list):

        combined = primary + secondary

        unique = []
        seen = set()

        for item in combined:

            key = json.dumps(
                item,
                sort_keys=True,
                default=str
            )

            if key not in seen:
                unique.append(item)
                seen.add(key)

        return unique

    if is_empty(primary):
        return secondary

    return primary


# ============================================================
# 7. SKILL RESULT HELPERS
# ============================================================

def get_category_results(skill_gap):

    if not isinstance(skill_gap, dict):
        return {}

    possible_keys = [
        "categories",
        "category_analysis",
        "category_results",
        "skill_categories"
    ]

    for key in possible_keys:

        value = skill_gap.get(key)

        if isinstance(value, dict) and value:
            return value

    return {}


def collect_category_skills(categories, skill_type):

    collected = []

    for details in categories.values():

        if not isinstance(details, dict):
            continue

        values = details.get(skill_type, [])

        collected.extend(
            flatten_values(values)
        )

    return unique_values(collected)


def get_skill_list(skill_gap, job_match, result, skill_type):
    """
    Retrieve skills from the available analyzer outputs.
    """

    possible_values = [
        skill_gap.get(skill_type),
        job_match.get(skill_type),
        result.get(skill_type)
    ]

    for value in possible_values:

        flattened = unique_values(
            flatten_values(value)
        )

        if flattened:
            return flattened

    categories = get_category_results(skill_gap)

    return collect_category_skills(
        categories,
        skill_type
    )


def get_skill_categories(skill_gap, job_match, result, key):

    possible_values = [
        job_match.get(key),
        skill_gap.get(key),
        result.get(key)
    ]

    for value in possible_values:

        if isinstance(value, dict) and value:
            return value

    return {}


def get_skill_gap(result, job_match):

    possible_values = [
        result.get("skill_gap_analysis"),
        result.get("skill_gap"),
        job_match.get("skill_gap_analysis"),
        job_match.get("skill_gap")
    ]

    for value in possible_values:

        if isinstance(value, dict) and value:
            return value

    return {}


# ============================================================
# 8. SIDEBAR
# ============================================================

with st.sidebar:

    st.title("🧠 RESUME AI")

    st.caption("AI-powered Resume Analysis System")

    st.divider()

    st.subheader("Modules")

    modules = [
        "Resume Processing",
        "Skill Extraction",
        "Entity Recognition",
        "Skill Gap Analysis",
        "Text Similarity",
        "Candidate Profiling"
    ]

    for module in modules:
        st.markdown(f"- {module}")

    st.divider()

    st.subheader("Supported Documents")

    st.markdown("""
    - PDF
    - DOCX
    - TXT
    """)

    st.divider()

    st.caption("Built with Python and Streamlit")


# ============================================================
# 9. MAIN HEADER
# ============================================================

st.title("AI Resume Skill Extractor")

st.write(
    "Analyse resumes, extract professional skills, "
    "identify candidate qualifications, and compare "
    "professional profiles against job requirements."
)

st.divider()


# ============================================================
# 10. INPUT SECTION
# ============================================================

left, right = st.columns(2)

with left:

    st.subheader("📄 Candidate Resume")

    uploaded_file = st.file_uploader(
        "Upload your resume",
        type=["pdf", "docx", "txt"],
        help="Supported formats: PDF, DOCX and TXT."
    )

    resume_text_input = st.text_area(
        "Or paste resume text",
        height=220,
        placeholder="Paste complete resume content here..."
    )


with right:

    st.subheader("💼 Job Description")

    job_description = st.text_area(
        "Enter job description",
        height=300,
        placeholder="Paste complete job description here..."
    )


# ============================================================
# 11. RESUME TEXT PROCESSING
# ============================================================

resume_text = ""

if uploaded_file is not None:

    try:

        resume_text = extract_resume_text(uploaded_file)

        if resume_text.strip():

            st.success(
                f"Successfully loaded: {uploaded_file.name}"
            )

            if resume_text_input.strip():

                st.info(
                    "Uploaded document takes priority "
                    "over pasted text."
                )

        else:

            st.warning(
                "No extractable text was found. "
                "The PDF may contain scanned pages."
            )

    except Exception as error:

        st.error(f"Could not read resume: {error}")

elif resume_text_input.strip():

    resume_text = resume_text_input

    st.success("Resume text loaded successfully.")


# ============================================================
# 12. INPUT VALIDATION AND ANALYSIS
# ============================================================

st.divider()

analyse_button = st.button(
    "🚀 Analyse Resume",
    use_container_width=True
)

if analyse_button:

    if not resume_text.strip():

        st.warning(
            "Please upload a resume or paste resume text."
        )

    elif not job_description.strip():

        st.warning(
            "Please enter a job description."
        )

    else:

        try:

            with st.spinner(
                "Processing resume and analysing candidate profile..."
            ):

                # A. MAIN ANALYSIS

                result = analyze_resume(
                    resume_text,
                    job_description
                )

                if not isinstance(result, dict):

                    raise TypeError(
                        "analyze_resume() must return a dictionary."
                    )

                # B. DIRECT ENTITY EXTRACTION

                extracted_entities = extract_entities(
                    resume_text
                )

                if not isinstance(extracted_entities, dict):

                    raise TypeError(
                        "extract_entities() must return a dictionary."
                    )

                # C. MERGE ENTITY RESULTS

                analyzer_entities = result.get(
                    "entities",
                    {}
                )

                if not isinstance(analyzer_entities, dict):
                    analyzer_entities = {}

                combined_entities = merge_data(
                    analyzer_entities,
                    extracted_entities
                )

                # Make experience data available under the
                # field expected by the profile builder.

                if not combined_entities.get("work_experience"):

                    combined_entities["work_experience"] = (
                        combined_entities.get(
                            "experience_details",
                            []
                        )
                    )

                result["entities"] = combined_entities

                # D. BUILD CANDIDATE PROFILE

                profile = build_candidate_profile(result)

                if not isinstance(profile, dict):

                    raise TypeError(
                        "build_candidate_profile() must return a dictionary."
                    )

                # E. SAVE RESULTS

                fingerprint = get_fingerprint(
                    resume_text,
                    job_description
                )

                st.session_state["analysis_result"] = result

                st.session_state["candidate_profile"] = profile

                st.session_state["input_fingerprint"] = fingerprint

            st.success(
                "Resume analysis completed successfully!"
            )

        except Exception as error:

            st.session_state["analysis_result"] = None
            st.session_state["candidate_profile"] = None
            st.session_state["input_fingerprint"] = None

            st.error(f"Analysis failed: {error}")
            st.exception(error)


# ============================================================
# 13. RESULTS VALIDATION
# ============================================================

saved_result = st.session_state.get(
    "analysis_result"
)

saved_profile = st.session_state.get(
    "candidate_profile"
)

saved_fingerprint = st.session_state.get(
    "input_fingerprint"
)

current_fingerprint = get_fingerprint(
    resume_text,
    job_description
)


if saved_result is None or saved_profile is None:

    st.info(
        "Upload a resume, enter a job description, "
        "and click Analyse Resume to view your results."
    )

elif current_fingerprint != saved_fingerprint:

    st.warning(
        "Your inputs have changed. "
        "Click Analyse Resume again to update the results."
    )

else:

    # ========================================================
    # 14. INITIALIZE ALL RESULT VARIABLES
    # ========================================================

    result = saved_result

    profile = saved_profile

    if not isinstance(result, dict):
        result = {}

    if not isinstance(profile, dict):
        profile = {}

    candidate = profile.get(
        "candidate_profile",
        {}
    )

    if not isinstance(candidate, dict):
        candidate = {}

    job_match = profile.get(
        "job_match",
        {}
    )

    if not isinstance(job_match, dict):
        job_match = {}

    entities = result.get(
        "entities",
        {}
    )

    if not isinstance(entities, dict):
        entities = {}

    skill_gap = get_skill_gap(
        result,
        job_match
    )

    categories = get_category_results(
        skill_gap
    )

    # ========================================================
    # 15. CENTRAL SKILL RESULTS
    # ========================================================

    matched = get_skill_list(
        skill_gap,
        job_match,
        result,
        "matched_skills"
    )

    missing = get_skill_list(
        skill_gap,
        job_match,
        result,
        "missing_skills"
    )

    required = unique_values(
        flatten_values(
            first_available(
                skill_gap.get("required_skills"),
                job_match.get("required_skills"),
                result.get("required_skills"),
                result.get("job_skill_list")
            )
        )
    )

    # Recover skills from category results when
    # top-level skill lists are unavailable.

    if not matched:

        matched = collect_category_skills(
            categories,
            "matched_skills"
        )

    if not missing:

        missing = collect_category_skills(
            categories,
            "missing_skills"
        )

    # ========================================================
    # 16. ANALYSIS DASHBOARD
    # ========================================================

    st.divider()

    st.header("📊 Analysis Dashboard")

    coverage = first_available(
        skill_gap.get("skill_coverage"),
        skill_gap.get("required_skill_coverage"),
        skill_gap.get("detected_skill_coverage"),
        job_match.get("skill_coverage"),
        result.get("skill_coverage")
    )

    similarity = first_available(
        result.get("similarity_score"),
        result.get("text_similarity"),
        job_match.get("similarity_score"),
        job_match.get("text_similarity")
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Skill Coverage",
        format_percentage(coverage)
    )

    col2.metric(
        "Text Similarity",
        format_percentage(similarity)
    )

    col3.metric(
        "Matched Skills",
        len(matched)
    )

    col4.metric(
        "Missing Skills",
        len(missing)
    )

    if len(required) < 5:

        st.warning(
            "A small number of job requirements were detected. "
            "Skill coverage may be less informative."
        )

    st.caption(
        "Skill coverage represents detected skill matches. "
        "Text similarity measures textual similarity. "
        "Neither score independently determines candidate suitability."
    )

    # ========================================================
    # 17. MATCHED AND MISSING SKILLS
    # ========================================================

    st.divider()

    match_col, missing_col = st.columns(2)

    with match_col:

        st.subheader("✅ Matched Skills")

        display_value(matched)

    with missing_col:

        st.subheader("❌ Missing Skills")

        display_value(missing)

    # ========================================================
    # 18. CATEGORY BREAKDOWN
    # ========================================================

    st.divider()

    st.subheader("📂 Skill Category Breakdown")

    if categories:

        for category, details in categories.items():

            if not isinstance(details, dict):
                continue

            with st.expander(
                str(category).replace("_", " ").title()
            ):

                category_coverage = details.get(
                    "coverage"
                )

                st.metric(
                    "Category Coverage",
                    format_percentage(category_coverage)
                )

                col1, col2 = st.columns(2)

                with col1:

                    st.markdown("**Matched**")

                    display_value(
                        details.get("matched_skills", [])
                    )

                with col2:

                    st.markdown("**Missing**")

                    display_value(
                        details.get("missing_skills", [])
                    )

    else:

        st.info(
            "No category-level matching information was returned."
        )

    # ========================================================
    # 19. EXTRACTED RESUME SKILLS
    # ========================================================

    st.divider()

    st.subheader("🧠 Extracted Resume Skills")

    skill_sources = [

        candidate.get("skills"),

        result.get("extracted_skills"),

        result.get("resume_skills")
    ]

    extracted_skills = {}

    for source in skill_sources:

        if isinstance(source, dict) and source:

            extracted_skills = source
            break

    if extracted_skills:

        for category, skills in extracted_skills.items():

            if not flatten_values(skills):
                continue

            with st.expander(
                str(category).replace("_", " ").title()
            ):

                display_value(skills)

    else:

        st.info("No extracted resume skills available.")

    # ========================================================
    # 20. STRUCTURED CANDIDATE PROFILE
    # ========================================================

    st.divider()

    st.header("👤 Structured Candidate Profile")

    candidate_name = candidate.get(
        "candidate_name"
    )

    if candidate_name:

        st.subheader(str(candidate_name))

    profile_stats = candidate.get(
        "statistics",
        {}
    )

    if not isinstance(profile_stats, dict):
        profile_stats = {}

    completeness = candidate.get(
        "completeness",
        {}
    )

    if not isinstance(completeness, dict):
        completeness = {}

    stats_col1, stats_col2, stats_col3, stats_col4 = (
        st.columns(4)
    )

    stats_col1.metric(
        "Total Skills",
        profile_stats.get("total_skills", 0)
    )

    stats_col2.metric(
        "Skill Domains",
        profile_stats.get("total_skill_categories", 0)
    )

    stats_col3.metric(
        "Education Records",
        profile_stats.get("total_education_records", 0)
    )

    stats_col4.metric(
        "Profile Completeness",
        format_percentage(
            completeness.get("percentage")
        )
    )

    completeness_score = min(
        max(
            get_score(
                completeness.get("percentage", 0)
            ) / 100,
            0.0
        ),
        1.0
    )

    st.progress(completeness_score)

    if completeness.get("missing_sections"):

        with st.expander(
            "Profile sections without detected information"
        ):

            display_value(
                completeness["missing_sections"]
            )

    # ========================================================
    # 21. CANDIDATE CONTACT INFORMATION
    # ========================================================

    st.divider()

    st.subheader("📇 Candidate Contact Information")

    contact_col1, contact_col2 = st.columns(2)

    with contact_col1:

        st.markdown("**Email Addresses**")

        display_value(
            candidate.get("emails", [])
        )

        st.markdown("**Phone Numbers**")

        display_value(
            candidate.get("phone_numbers", [])
        )

    with contact_col2:

        st.markdown("**URLs and Profiles**")

        display_value(
            candidate.get("urls", [])
        )

    # ========================================================
    # 22. PROFESSIONAL DOMAINS
    # ========================================================

    st.subheader("Professional Domains")

    domains = candidate.get(
        "detected_domains",
        []
    )

    display_value(domains)

    # ========================================================
    # 23. CANDIDATE SKILLS BY DOMAIN
    # ========================================================

    st.subheader("Candidate Skills by Domain")

    candidate_skills = candidate.get(
        "skills",
        {}
    )

    if isinstance(candidate_skills, dict) and candidate_skills:

        for category, skills in candidate_skills.items():

            with st.expander(
                str(category).replace("_", " ").title()
            ):

                display_value(skills)

    else:

        st.info("No candidate skills available.")

    # ========================================================
    # 24. ACADEMIC AND PROFESSIONAL INFORMATION
    # ========================================================

    st.divider()

    st.subheader(
        "🎓 Academic and Professional Information"
    )

    entity_sections = [

        ("education", "Education"),

        ("education_details", "Education Details"),

        ("education_subjects", "Academic Subjects"),

        ("education_records", "Education Records"),

        ("experience_years", "Experience Years"),

        ("total_experience_years", "Total Experience"),

        ("employment_dates", "Employment Dates"),

        ("employment_periods", "Employment Periods"),

        ("experience_details", "Work Experience"),

        ("work_experience", "Work Experience Records"),

        ("training", "Training"),

        ("certifications", "Certifications"),

        ("projects", "Projects"),

        ("project_records", "Structured Project Records"),

        ("achievements", "Achievements"),

        ("languages", "Languages"),

        ("publications", "Publications"),

        ("volunteering", "Volunteering"),

        ("awards", "Awards"),

        ("contact_information", "Contact Information")
    ]

    for key, label in entity_sections:

        value = entities.get(key)

        with st.expander(label):

            display_value(value)

    # ========================================================
    # 25. JOB MATCH PROFILE
    # ========================================================

    st.divider()

    st.header("🎯 Job Match Profile")

    required_categories = get_skill_categories(
        skill_gap,
        job_match,
        result,
        "required_skill_categories"
    )

    matched_categories = get_skill_categories(
        skill_gap,
        job_match,
        result,
        "matched_skill_categories"
    )

    missing_categories = get_skill_categories(
        skill_gap,
        job_match,
        result,
        "missing_skill_categories"
    )

    match_sections = {

        "Required Skills": required,

        "Matched Skills": matched,

        "Missing Skills": missing,

        "Required Skill Categories": required_categories,

        "Matched Skill Categories": matched_categories,

        "Missing Skill Categories": missing_categories
    }

    for label, values in match_sections.items():

        with st.expander(label):

            display_value(values)

    # ========================================================
    # 26. ANALYSIS DETAILS
    # ========================================================

    with st.expander("View Analysis Details"):

        st.markdown("**Skill Gap Analysis Keys**")

        st.write(list(skill_gap.keys()))

        st.markdown("**Analyzer Result Keys**")

        st.write(list(result.keys()))

        st.markdown("**Job Match Keys**")

        st.write(list(job_match.keys()))

    # ========================================================
    # 27. EXPORT ANALYSIS
    # ========================================================

    st.divider()

    st.header("📥 Export Analysis")

    report = {

        "analysis": result,

        "candidate_profile": profile
    }

    json_report = json.dumps(
        report,
        indent=4,
        ensure_ascii=False,
        default=str
    )

    st.download_button(
        label="⬇ Download Complete JSON Report",
        data=json_report,
        file_name="resume_analysis_report.json",
        mime="application/json",
        use_container_width=True
    )

    st.caption(
        "The report contains extracted information and "
        "analytical results. Review extracted records before "
        "using them for recruitment decisions."
    )
