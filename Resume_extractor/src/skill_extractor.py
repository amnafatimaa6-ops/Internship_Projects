
# ============================================================
# AI RESUME SKILL EXTRACTOR
# MODULE: MULTI-DOMAIN SKILL EXTRACTION ENGINE
# VERSION: 2.0
# ============================================================

import re


# ============================================================
# 1. MULTI-DOMAIN SKILL DATABASE
# ============================================================

SKILL_DATABASE = {

    # --------------------------------------------------------
    # PROGRAMMING LANGUAGES
    # --------------------------------------------------------

    "programming_languages": {

        "Python": ["python"],
        "Java": ["java"],
        "C++": ["c++", "cpp", "c plus plus"],
        "C#": ["c#", "c sharp"],
        "JavaScript": ["javascript", "js"],
        "TypeScript": ["typescript"],
        "R": ["r programming", "r language"],
        "SQL": ["sql", "structured query language"],
        "PHP": ["php"],
        "Ruby": ["ruby"],
        "Go": ["golang", "go programming"],
        "Rust": ["rust"],
        "Swift": ["swift"],
        "Kotlin": ["kotlin"],
        "Dart": ["dart"],
        "MATLAB": ["matlab"],
        "Bash": ["bash", "shell scripting"],
        "PowerShell": ["powershell"],
        "Scala": ["scala"],
        "Perl": ["perl"],
        "Objective-C": ["objective-c", "objective c"],
        "Assembly": ["assembly language"]
    },

    # --------------------------------------------------------
    # SOFTWARE DEVELOPMENT
    # --------------------------------------------------------

    "software_development": {

        "Object-Oriented Programming": [
            "object oriented programming", "oop"
        ],
        "Data Structures": ["data structures"],
        "Algorithms": ["algorithms", "algorithm design"],
        "API Development": ["api development"],
        "REST APIs": ["rest api", "restful api", "rest apis"],
        "GraphQL": ["graphql"],
        "Microservices": ["microservices", "microservices architecture"],
        "Software Testing": ["software testing"],
        "Unit Testing": ["unit testing"],
        "Integration Testing": ["integration testing"],
        "Debugging": ["debugging"],
        "System Design": ["system design"],
        "Version Control": ["version control"],
        "Software Architecture": ["software architecture"],
        "CI/CD": [
            "ci/cd", "continuous integration",
            "continuous deployment", "continuous delivery"
        ],
        "Agile Development": ["agile development"],
        "Design Patterns": ["design patterns"],
        "Full Stack Development": [
            "full stack development", "full-stack development"
        ],
        "Frontend Development": [
            "frontend development", "front-end development"
        ],
        "Backend Development": [
            "backend development", "back-end development"
        ],
        "Responsive Design": ["responsive design"],
        "Web Development": ["web development"],
        "Application Development": ["application development"],
        "Object Relational Mapping": [
            "object relational mapping", "orm"
        ]
    },

    # --------------------------------------------------------
    # ARTIFICIAL INTELLIGENCE & MACHINE LEARNING
    # --------------------------------------------------------

    "artificial_intelligence": {

        "Artificial Intelligence": ["artificial intelligence", "ai"],
        "Machine Learning": ["machine learning", "ml"],
        "Deep Learning": ["deep learning"],
        "Natural Language Processing": [
            "natural language processing", "nlp"
        ],
        "Computer Vision": ["computer vision"],
        "Reinforcement Learning": ["reinforcement learning"],
        "Generative AI": ["generative ai", "gen ai"],
        "Large Language Models": [
            "large language models", "large language model",
            "llm", "llms"
        ],
        "Retrieval Augmented Generation": [
            "retrieval augmented generation",
            "retrieval-augmented generation", "rag"
        ],
        "Neural Networks": ["neural networks", "neural network"],
        "Predictive Modeling": [
            "predictive modeling", "predictive modelling"
        ],
        "Feature Engineering": ["feature engineering"],
        "Model Training": [
            "model training", "training machine learning models"
        ],
        "Model Evaluation": [
            "model evaluation", "model performance evaluation"
        ],
        "Model Deployment": [
            "model deployment", "deploying machine learning models"
        ],
        "Transfer Learning": ["transfer learning"],
        "Fine-Tuning": [
            "fine tuning", "fine-tuning", "model fine tuning"
        ],
        "Prompt Engineering": ["prompt engineering"],
        "Recommendation Systems": [
            "recommendation systems", "recommender systems"
        ],
        "Time Series Forecasting": [
            "time series forecasting", "time-series forecasting"
        ],
        "Anomaly Detection": ["anomaly detection"],
        "Hyperparameter Tuning": [
            "hyperparameter tuning", "hyperparameter optimization"
        ],
        "AI Agents": [
            "ai agents", "ai agent",
            "artificial intelligence agents"
        ],
        "Agentic AI": ["agentic ai"],
        "Vector Embeddings": [
            "vector embeddings", "text embeddings", "embeddings"
        ],
        "Semantic Search": ["semantic search"],
        "Model Inference": ["model inference"],
        "Explainable AI": ["explainable ai", "xai"],
        "AI Evaluation": [
            "ai evaluation", "llm evaluation", "llm evaluations"
        ],
        "Retrieval Evaluation": [
            "retrieval evaluation", "rag evaluation"
        ],
        "Multimodal AI": ["multimodal ai", "multimodal learning"],
        "Knowledge Graphs": ["knowledge graphs", "knowledge graph"],
        "Computer-Aided Diagnosis": ["computer aided diagnosis"],
        "Synthetic Data Generation": ["synthetic data generation"]
    },

    # --------------------------------------------------------
    # AI / ML FRAMEWORKS
    # --------------------------------------------------------

    "ai_ml_frameworks": {

        "TensorFlow": ["tensorflow"],
        "PyTorch": ["pytorch"],
        "Scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
        "Keras": ["keras"],
        "Hugging Face": ["hugging face", "huggingface"],
        "OpenCV": ["opencv"],
        "spaCy": ["spacy"],
        "NLTK": ["nltk"],
        "XGBoost": ["xgboost"],
        "LightGBM": ["lightgbm"],
        "LangChain": ["langchain"],
        "Transformers": [
            "transformers library", "hugging face transformers"
        ],
        "LangGraph": ["langgraph"],
        "LlamaIndex": ["llamaindex", "llama index"],
        "Sentence Transformers": [
            "sentence transformers", "sentence-transformers"
        ],
        "ONNX": ["onnx"],
        "FastAI": ["fastai"],
        "JAX": ["jax"],
        "MLflow": ["mlflow"],
        "TensorFlow Lite": ["tensorflow lite", "tflite"],
        "CatBoost": ["catboost"],
        "DVC": ["data version control"],
        "Ollama": ["ollama"],
        "Haystack": ["haystack"],
        "vLLM": ["vllm"],
        "Gradio": ["gradio"]
    },

    # --------------------------------------------------------
    # DATA SCIENCE & ANALYTICS
    # --------------------------------------------------------

    "data_science": {

        "Data Science": ["data science", "data scientist"],
        "Data Analysis": ["data analysis", "data analytics"],
        "Exploratory Data Analysis": [
            "exploratory data analysis", "eda"
        ],
        "Statistical Analysis": ["statistical analysis"],
        "Data Mining": ["data mining"],
        "Data Cleaning": ["data cleaning", "data preprocessing"],
        "Data Visualization": [
            "data visualization", "data visualisation",
            "visualization of data", "visualisation of data"
        ],
        "Big Data": ["big data"],
        "Data Modeling": ["data modeling", "data modelling"],
        "Business Intelligence": [
            "business intelligence", "business intelligence tools"
        ],
        "Hypothesis Testing": ["hypothesis testing"],
        "Regression Analysis": ["regression analysis"],
        "A/B Testing": ["a/b testing", "ab testing"],
        "Data Wrangling": ["data wrangling"],
        "Statistical Modeling": [
            "statistical modeling", "statistical modelling"
        ],
        "Time Series Analysis": ["time series analysis"],
        "Data Engineering": ["data engineering"],
        "ETL": ["etl", "extract transform load"],
        "ELT": ["elt", "extract load transform"],
        "Data Pipelines": ["data pipelines", "data pipeline"],
        "Data Warehousing": ["data warehousing"],
        "Data Quality": [
            "data quality", "data validation",
            "data integrity", "data accuracy"
        ]
    },

    # --------------------------------------------------------
    # DATA LIBRARIES & ANALYTICS TOOLS
    # --------------------------------------------------------

    "data_libraries": {

        "NumPy": ["numpy"],
        "Pandas": ["pandas"],
        "Matplotlib": ["matplotlib"],
        "Seaborn": ["seaborn"],
        "Plotly": ["plotly"],
        "SciPy": ["scipy"],
        "Power BI": ["power bi"],
        "Tableau": ["tableau"],
        "Excel": ["microsoft excel", "excel"],
        "Looker": ["looker"],
        "Apache Spark": ["apache spark", "pyspark"],
        "Polars": ["polars"],
        "Dask": ["dask"]
    },

    # --------------------------------------------------------
    # DATABASES & VECTOR DATABASES
    # --------------------------------------------------------

    "databases": {

        "MySQL": ["mysql"],
        "PostgreSQL": ["postgresql", "postgres"],
        "MongoDB": ["mongodb"],
        "SQLite": ["sqlite"],
        "Microsoft SQL Server": [
            "microsoft sql server", "sql server"
        ],
        "Oracle Database": ["oracle database", "oracle db"],
        "Redis": ["redis"],
        "Firebase": ["firebase"],
        "Cassandra": ["cassandra"],
        "Database Management": ["database management", "dbms"],
        "ChromaDB": ["chromadb", "chroma db"],
        "FAISS": ["faiss"],
        "Pinecone": ["pinecone"],
        "Weaviate": ["weaviate"],
        "Qdrant": ["qdrant"],
        "Milvus": ["milvus"],
        "Vector Databases": ["vector database", "vector databases"],
        "Elasticsearch": ["elasticsearch"],
        "DynamoDB": ["dynamodb"],
        "Supabase": ["supabase"],
        "Neo4j": ["neo4j"]
    },

    # --------------------------------------------------------
    # CLOUD & DEVOPS
    # --------------------------------------------------------

    "cloud_and_devops": {

        "AWS": ["amazon web services", "aws"],
        "Microsoft Azure": ["microsoft azure", "azure"],
        "Google Cloud": ["google cloud platform", "gcp"],
        "Docker": ["docker"],
        "Kubernetes": ["kubernetes", "k8s"],
        "Git": ["git"],
        "GitHub": ["github"],
        "GitLab": ["gitlab"],
        "Jenkins": ["jenkins"],
        "Linux": ["linux"],
        "MLOps": ["mlops"],
        "Terraform": ["terraform"],
        "Apache Airflow": ["apache airflow", "airflow"],
        "Ansible": ["ansible"],
        "Prometheus": ["prometheus"],
        "Grafana": ["grafana"],
        "Nginx": ["nginx"],
        "CI/CD Pipelines": ["ci/cd pipelines"],
        "Serverless Computing": ["serverless computing"]
    },

    # --------------------------------------------------------
    # WEB & APPLICATION DEVELOPMENT
    # --------------------------------------------------------

    "web_development": {

        "HTML": ["html", "html5"],
        "CSS": ["css", "css3"],
        "React": ["react", "reactjs", "react.js"],
        "Angular": ["angular"],
        "Vue.js": ["vue.js", "vuejs"],
        "Svelte": ["svelte"],
        "Node.js": ["node.js", "nodejs"],
        "Express.js": ["express.js", "expressjs"],
        "FastAPI": ["fastapi"],
        "Flask": ["flask"],
        "Django": ["django"],
        "Streamlit": ["streamlit"],
        "Next.js": ["next.js", "nextjs"],
        "Bootstrap": ["bootstrap"],
        "Tailwind CSS": ["tailwind css"],
        "Spring Boot": ["spring boot"],
        "Laravel": ["laravel"],
        ".NET": [".net", "dotnet"],
        "ASP.NET": ["asp.net"],
        "Ruby on Rails": ["ruby on rails"],
        "WordPress": ["wordpress"],
        "jQuery": ["jquery"],
        "Webpack": ["webpack"],
        "Vite": ["vite"],
        "WebSockets": ["websockets", "web sockets"],
        "OAuth": ["oauth", "oauth2"],
        "JWT": ["jwt", "json web tokens"]
    },

    # --------------------------------------------------------
    # ENGINEERING
    # --------------------------------------------------------

    "engineering": {

        "AutoCAD": ["autocad"],
        "SolidWorks": ["solidworks"],
        "CATIA": ["catia"],
        "MATLAB Engineering": ["matlab engineering"],
        "ANSYS": ["ansys"],
        "Finite Element Analysis": [
            "finite element analysis", "fea"
        ],
        "Computer-Aided Design": [
            "computer aided design", "cad"
        ],
        "Computer-Aided Manufacturing": [
            "computer aided manufacturing", "cam"
        ],
        "3D Modeling": ["3d modeling", "3d modelling"],
        "Robotics": ["robotics"],
        "Embedded Systems": ["embedded systems"],
        "Circuit Design": ["circuit design"],
        "PLC Programming": ["plc programming"],
        "Mechanical Design": ["mechanical design"],
        "Electrical Engineering": ["electrical engineering"],
        "Thermodynamics": ["thermodynamics"],
        "Fluid Mechanics": ["fluid mechanics"],
        "PCB Design": ["pcb design"],
        "Control Systems": ["control systems"],
        "Computer-Aided Engineering": [
            "computer aided engineering", "cae"
        ]
    },

    # --------------------------------------------------------
    # HEALTHCARE
    # --------------------------------------------------------

    "healthcare": {

        "Patient Care": ["patient care"],
        "Clinical Research": ["clinical research"],
        "Medical Terminology": ["medical terminology"],
        "Clinical Documentation": ["clinical documentation"],
        "Patient Assessment": ["patient assessment"],
        "Healthcare Administration": ["healthcare administration"],
        "Medical Imaging": ["medical imaging"],
        "Phlebotomy": ["phlebotomy"],
        "Nursing": ["nursing"],
        "First Aid": ["first aid"],
        "Public Health": ["public health"],
        "Epidemiology": ["epidemiology"],
        "Electronic Health Records": [
            "electronic health records", "ehr"
        ],
        "Laboratory Diagnostics": ["laboratory diagnostics"]
    },

    # --------------------------------------------------------
    # BUSINESS & FINANCE
    # --------------------------------------------------------

    "business_and_finance": {

        "Financial Analysis": ["financial analysis"],
        "Financial Modeling": [
            "financial modeling", "financial modelling"
        ],
        "Accounting": ["accounting"],
        "Bookkeeping": ["bookkeeping"],
        "Auditing": ["auditing"],
        "Budgeting": ["budgeting"],
        "Risk Management": ["risk management"],
        "Investment Analysis": ["investment analysis"],
        "Taxation": ["taxation"],
        "Corporate Finance": ["corporate finance"],
        "Financial Reporting": ["financial reporting"],
        "Business Analysis": ["business analysis"],
        "Market Research": ["market research"],
        "Strategic Planning": ["strategic planning"],
        "Supply Chain Management": ["supply chain management"],
        "Operations Management": ["operations management"],
        "Entrepreneurship": ["entrepreneurship"]
    },

    # --------------------------------------------------------
    # MARKETING
    # --------------------------------------------------------

    "marketing": {

        "Digital Marketing": ["digital marketing"],
        "Search Engine Optimization": [
            "search engine optimization", "seo"
        ],
        "Search Engine Marketing": [
            "search engine marketing", "sem"
        ],
        "Social Media Marketing": ["social media marketing"],
        "Content Marketing": ["content marketing"],
        "Email Marketing": ["email marketing"],
        "Google Analytics": ["google analytics"],
        "Google Ads": ["google ads"],
        "Brand Management": ["brand management"],
        "Copywriting": ["copywriting"],
        "Public Relations": ["public relations"],
        "Campaign Management": ["campaign management"],
        "Market Segmentation": ["market segmentation"]
    },

    # --------------------------------------------------------
    # UI/UX & DESIGN
    # --------------------------------------------------------

    "design": {

        "UI Design": ["ui design", "user interface design"],
        "UX Design": ["ux design", "user experience design"],
        "Figma": ["figma"],
        "Adobe Photoshop": ["adobe photoshop", "photoshop"],
        "Adobe Illustrator": ["adobe illustrator"],
        "Adobe XD": ["adobe xd"],
        "Wireframing": ["wireframing"],
        "Prototyping": ["prototyping"],
        "Graphic Design": ["graphic design"],
        "Typography": ["typography"],
        "Visual Design": ["visual design"],
        "Interaction Design": ["interaction design"],
        "Design Systems": ["design systems"]
    },

    # --------------------------------------------------------
    # EDUCATION & RESEARCH
    # --------------------------------------------------------

    "education_and_research": {

        "Curriculum Development": ["curriculum development"],
        "Lesson Planning": ["lesson planning"],
        "Instructional Design": ["instructional design"],
        "Classroom Management": ["classroom management"],
        "Educational Assessment": ["educational assessment"],
        "Academic Research": ["academic research"],
        "Scientific Writing": ["scientific writing"],
        "Research Methodology": ["research methodology"],
        "Literature Review": ["literature review"],
        "Laboratory Techniques": ["laboratory techniques"],
        "Experimental Design": ["experimental design"],
        "Scientific Data Analysis": ["scientific data analysis"]
    },

    # --------------------------------------------------------
    # PROJECT MANAGEMENT
    # --------------------------------------------------------

    "project_management": {

        "Project Management": ["project management"],
        "Agile": ["agile methodology", "agile"],
        "Scrum": ["scrum"],
        "Kanban": ["kanban"],
        "Jira": ["jira"],
        "Trello": ["trello"],
        "Project Planning": ["project planning"],
        "Stakeholder Management": ["stakeholder management"],
        "Team Leadership": ["team leadership"],
        "Resource Management": ["resource management"],
        "Time Management": ["time management"]
    },

    # --------------------------------------------------------
    # LEGAL & COMPLIANCE
    # --------------------------------------------------------

    "legal_and_compliance": {

        "Legal Research": ["legal research"],
        "Contract Drafting": ["contract drafting"],
        "Contract Management": ["contract management"],
        "Corporate Law": ["corporate law"],
        "Intellectual Property": ["intellectual property"],
        "Regulatory Compliance": ["regulatory compliance"],
        "Data Protection": ["data protection"],
        "GDPR": ["gdpr"],
        "Policy Analysis": ["policy analysis"]
    },

    # --------------------------------------------------------
    # CYBERSECURITY & NETWORKING
    # --------------------------------------------------------

    "cybersecurity_and_networking": {

        "Cybersecurity": ["cybersecurity", "cyber security"],
        "Network Security": ["network security"],
        "Ethical Hacking": ["ethical hacking"],
        "Penetration Testing": ["penetration testing"],
        "Information Security": ["information security"],
        "Cryptography": ["cryptography"],
        "Firewall Management": ["firewall management"],
        "Network Administration": ["network administration"],
        "TCP/IP": ["tcp/ip"],
        "Incident Response": ["incident response"],
        "Vulnerability Assessment": ["vulnerability assessment"],
        "Security Auditing": ["security auditing"],
        "SIEM": ["siem"],
        "Identity and Access Management": [
            "identity and access management"
        ]
    },

    # --------------------------------------------------------
    # PROFESSIONAL SKILLS
    # --------------------------------------------------------

    "professional_skills": {

        "Communication": [
            "communication", "communication skills",
            "verbal communication", "written communication"
        ],
        "Leadership": [
            "leadership", "leadership skills"
        ],
        "Problem Solving": [
            "problem solving", "problem-solving",
            "problem solver"
        ],
        "Critical Thinking": ["critical thinking"],
        "Teamwork": [
            "teamwork", "team work", "team collaboration"
        ],
        "Analytical Thinking": [
            "analytical thinking", "analytical skills"
        ],
        "Decision Making": [
            "decision making", "decision-making"
        ],
        "Research Skills": ["research skills"],
        "Presentation Skills": ["presentation skills"],
        "Adaptability": ["adaptability", "flexibility"],
        "Attention to Detail": [
            "attention to detail", "detail oriented",
            "detail-oriented"
        ],
        "Conflict Resolution": ["conflict resolution"]
    }
}


# ============================================================
# 2. JOB ROLES & PROFESSIONAL TITLES
# ============================================================

JOB_ROLES = {

    "Full Stack Developer": [
        "full stack developer", "full-stack developer",
        "fullstack developer", "full stack engineer"
    ],

    "Frontend Developer": [
        "frontend developer", "front-end developer",
        "frontend engineer"
    ],

    "Backend Developer": [
        "backend developer", "back-end developer",
        "backend engineer"
    ],

    "Software Engineer": [
        "software engineer", "software developer"
    ],

    "Web Developer": ["web developer"],

    "AI Engineer": [
        "ai engineer", "artificial intelligence engineer"
    ],

    "Machine Learning Engineer": [
        "machine learning engineer", "ml engineer"
    ],

    "Data Scientist": [
        "data scientist", "applied data scientist"
    ],

    "Data Analyst": ["data analyst"],

    "Data Engineer": ["data engineer"],

    "DevOps Engineer": ["devops engineer", "dev ops engineer"],

    "Cloud Engineer": ["cloud engineer"],

    "MLOps Engineer": ["mlops engineer"],

    "NLP Engineer": ["nlp engineer"],

    "Computer Vision Engineer": ["computer vision engineer"],

    "Mobile App Developer": ["mobile app developer"],

    "Android Developer": ["android developer"],

    "iOS Developer": ["ios developer"],

    "UI/UX Designer": [
        "ui ux designer", "ui/ux designer",
        "user experience designer"
    ],

    "Cybersecurity Analyst": [
        "cybersecurity analyst", "security analyst"
    ],

    "Research Scientist": ["research scientist"],

    "Database Administrator": [
        "database administrator", "database admin", "dba"
    ],

    "QA Engineer": [
        "qa engineer", "quality assurance engineer"
    ],

    "Product Manager": ["product manager"],

    "Data Architect": ["data architect"],

    "Solutions Architect": ["solutions architect"],

    "Embedded Systems Engineer": [
        "embedded systems engineer", "embedded software engineer"
    ]
}


# ============================================================
# 3. TEXT NORMALIZATION
# ============================================================

def normalize_text(text):

    if not isinstance(text, str):
        return ""

    text = text.casefold()

    text = re.sub(r"[‐-‒–—]", "-", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# 4. ALIAS MATCHING
# ============================================================

def alias_matches(text, alias):

    text = normalize_text(text)
    alias = normalize_text(alias)

    if not text or not alias:
        return False

    parts = alias.split()

    alias_pattern = r"[\s\-_]+".join(
        re.escape(part) for part in parts
    )

    pattern = (
        r"(?<![a-z0-9])"
        + alias_pattern
        + r"(?![a-z0-9])"
    )

    return bool(
        re.search(pattern, text, re.IGNORECASE)
    )


# ============================================================
# 5. SKILL EXTRACTION ENGINE
# ============================================================

def extract_skills(text):

    text = normalize_text(text)

    if not text:
        return {}

    extracted_skills = {}

    for category, skills in SKILL_DATABASE.items():

        matched_skills = []

        for canonical_name, aliases in skills.items():

            if any(
                alias_matches(text, alias)
                for alias in aliases
            ):

                matched_skills.append(canonical_name)

        if matched_skills:

            extracted_skills[category] = sorted(
                set(matched_skills)
            )

    return extracted_skills


# ============================================================
# 6. JOB ROLE RECOGNITION
# ============================================================

def extract_job_roles(text):

    text = normalize_text(text)

    if not text:
        return []

    detected_roles = []

    for role, aliases in JOB_ROLES.items():

        if any(
            alias_matches(text, alias)
            for alias in aliases
        ):

            detected_roles.append(role)

    return sorted(set(detected_roles))


# ============================================================
# 7. FLATTEN EXTRACTED SKILLS
# ============================================================

def get_all_skills(extracted_skills):

    if not isinstance(extracted_skills, dict):
        return []

    return sorted({

        skill

        for skills in extracted_skills.values()

        if isinstance(skills, list)

        for skill in skills
    })


# ============================================================
# 8. SKILL COUNT
# ============================================================

def get_skill_count(extracted_skills):

    return len(get_all_skills(extracted_skills))


# ============================================================
# 9. DETECTED DOMAINS
# ============================================================

def get_detected_domains(extracted_skills):

    if not isinstance(extracted_skills, dict):
        return []

    return [
        category
        for category, skills in extracted_skills.items()
        if isinstance(skills, list) and skills
    ]


# ============================================================
# 10. SKILL EXTRACTION WITH REQUIRED/PREFERRED CONTEXT
# ============================================================

def extract_job_skill_requirements(text):

    if not isinstance(text, str) or not text.strip():

        return {
            "required_skills": [],
            "preferred_skills": [],
            "all_detected_skills": []
        }

    normalized = normalize_text(text)

    all_detected = get_all_skills(
        extract_skills(normalized)
    )

    required = []
    preferred = []

    required_patterns = [
        r"\brequired\b",
        r"\bmust have\b",
        r"\bmandatory\b",
        r"\bessential\b",
        r"\bminimum requirements\b"
    ]

    preferred_patterns = [
        r"\bpreferred\b",
        r"\bdesired\b",
        r"\bnice to have\b",
        r"\bbonus points\b",
        r"\bplus\b"
    ]

    required_positions = [
        m.start()
        for pattern in required_patterns
        for m in re.finditer(pattern, normalized)
    ]

    preferred_positions = [
        m.start()
        for pattern in preferred_patterns
        for m in re.finditer(pattern, normalized)
    ]

    def get_context(position):

        start = max(0, position - 100)
        end = min(len(normalized), position + 400)

        return normalized[start:end]

    for skill in all_detected:

        aliases = []

        for category in SKILL_DATABASE.values():

            if skill in category:
                aliases = category[skill]
                break

        is_required = False
        is_preferred = False

        for alias in aliases:

            for position in required_positions:

                if alias_matches(
                    get_context(position), alias
                ):
                    is_required = True

            for position in preferred_positions:

                if alias_matches(
                    get_context(position), alias
                ):
                    is_preferred = True

        if is_required:
            required.append(skill)

        elif is_preferred:
            preferred.append(skill)

    return {
        "required_skills": sorted(set(required)),
        "preferred_skills": sorted(set(preferred)),
        "all_detected_skills": all_detected
    }


# ============================================================
# 11. COMPLETE TEXT ANALYSIS
# ============================================================

def analyze_text(text):

    if not isinstance(text, str) or not text.strip():

        return {
            "job_roles": [],
            "extracted_skills": {},
            "all_skills": [],
            "skill_count": 0,
            "detected_domains": []
        }

    roles = extract_job_roles(text)

    skills = extract_skills(text)

    return {
        "job_roles": roles,
        "extracted_skills": skills,
        "all_skills": get_all_skills(skills),
        "skill_count": get_skill_count(skills),
        "detected_domains": get_detected_domains(skills)
    }


# ============================================================
# 12. TESTING
# ============================================================

if __name__ == "__main__":

    sample_text = """

    We are hiring a Data Scientist.

    Required Skills:
    Python, SQL, Business Intelligence,
    Communication, Data Quality,
    Data Science, Data Visualization,
    GitHub and Problem Solving.

    Preferred Skills:
    TensorFlow, Docker and Machine Learning.

    Experience with data analysis,
    statistical analysis and data pipelines.

    """

    results = analyze_text(sample_text)

    requirements = extract_job_skill_requirements(
        sample_text
    )

    print("\nJOB ROLES")
    print("=" * 50)

    for role in results["job_roles"]:
        print("-", role)

    print("\nEXTRACTED SKILLS")
    print("=" * 50)

    for category, skills in results["extracted_skills"].items():

        print(f"\n{category.upper()}")

        for skill in skills:
            print("-", skill)

    print("\nREQUIRED SKILLS")
    print("=" * 50)

    for skill in requirements["required_skills"]:
        print("-", skill)

    print("\nPREFERRED SKILLS")
    print("=" * 50)

    for skill in requirements["preferred_skills"]:
        print("-", skill)

    print("\nSUMMARY")
    print("=" * 50)

    print("Total Skills:", results["skill_count"])

    print(
        "Detected Domains:",
        results["detected_domains"]
    )

    expected = [
        "Business Intelligence",
        "Communication",
        "Data Quality",
        "Data Science",
        "Data Visualization",
        "GitHub",
        "Problem Solving"
    ]

    print("\nVERIFICATION")
    print("=" * 50)

    for skill in expected:

        status = (
            "PASS"
            if skill in results["all_skills"]
            else "FAIL"
        )

        print(f"{status}: {skill}")
