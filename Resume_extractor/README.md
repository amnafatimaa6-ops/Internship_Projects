# 🧠 AI Resume Skill Extractor

Hi! I built this app for my internship. You give it a resume and a job description, and it shows you which skills match and which ones are missing.

**🚀 Try it here:** https://ai-resume-skill-extractor-pd37mgwqt8qi4evavsrntt.streamlit.app/

## See it working

**1. First, I upload a resume and paste the job description** (here it's a sample data analyst resume)

![Resume upload and job description screen](demo.gif)

**2. Then I get the results** (this one is from a different example, a software developer)

![Dashboard with skill coverage, matched skills and missing skills](demo2.gif)

## What my app can do

- Read resumes in **PDF, DOCX or TXT**, or as pasted text
- Find skills using a list of **343 skills in 19 categories**, including tech, healthcare, business and design
- Show you **matched** and **missing** skills, also grouped by category
- Pick out details like education, experience, projects, certifications and contact information
- Let you download everything as a **JSON report**

## How I made it work

1. **Read:** first, the app gets the text out of your file.
2. **Find:** it looks for skill names and short forms, like `ML` for Machine Learning.
3. **Compare:** it checks your skills against what the job asks for.
4. **Score:** you get two numbers.

| Score | Meaning |
|---|---|
| **Skill Coverage** | Share of the job's skills found in the resume. If the job description marks skills as required, only those are counted. |
| **Text Similarity** | How alike the wording of the two texts is (TF-IDF and cosine similarity). |

Just to be clear, I used rules and classic text analysis here. There's no large language model or trained resume classifier behind it.

## Want to run it yourself?

```bash
git clone https://github.com/amnafatimaa6-ops/Internship_Projects.git
cd Internship_Projects/Resume_extractor
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

On macOS or Linux, use `source venv/bin/activate` instead of `venv\Scripts\activate`.

## What's inside

```text
Resume_extractor/
├── app.py                  # Streamlit dashboard
├── requirements.txt        # Python packages
├── demo.gif, demo2.gif     # Demo recordings
└── src/
    ├── analyzer.py         # Runs the full analysis
    ├── skill_extractor.py  # Skill list and matching
    ├── skill_gap.py        # Matched and missing skills
    ├── similarity.py       # Text similarity score
    ├── entity_extractor.py # Education, experience, contacts
    ├── preprocessing.py    # Cleans the text
    ├── profile_builder.py  # Builds the candidate profile
    └── text_extraction.py  # Reads PDF/DOCX from a file path (not used by the app)
```

## Tools I used

Python · Streamlit · scikit-learn · pypdf · python-docx · PyMuPDF

## What it can't do yet

- It only finds skills that are on my list.
- It can't read scanned (image-only) PDFs.
- It can get details wrong or miss some, so please double-check them.
- The scores are only a guide. Please don't judge a candidate by them alone.
