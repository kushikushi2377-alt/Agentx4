import re
from pathlib import Path
from pypdf import PdfReader
from docx import Document


def empty_candidate(candidate_id):
    return {
        "candidate_id": candidate_id,
        "name": None,
        "email": None,
        "phone": None,
        "education": [],
        "skills": [],
        "experience": [],
        "years_of_experience": None,
        "certifications": [],
        "projects": [],
        "missing_info": []
    }
def parse_resume_text(text, candidate_id):
    candidate = empty_candidate(candidate_id)
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    if not lines:
        candidate["missing_info"] = [
            "Name", "Email", "Phone", "Education", "Skills", "Experience"
        ]
        return candidate

    # Extract name
    first_line = lines[0]
    if len(first_line.split()) >= 2 and first_line.replace(" ", "").isalpha():
        candidate["name"] = first_line

    # Extract email
    email = re.search(r'[\w.+-]+@[\w.-]+\.\w+', text)
    if email:
        candidate["email"] = email.group()

    # Extract phone
    phone = re.search(r'\b[6-9]\d{9}\b', text)
    if phone:
        candidate["phone"] = phone.group()

    # Extract skills
    known_skills = [
        "Python", "Java", "C", "C++", "SQL", "HTML", "CSS",
        "JavaScript", "React", "Machine Learning", "Deep Learning",
        "Data Analysis", "Excel", "Power BI", "Tableau",
        "Communication", "Leadership"
    ]

    for skill in known_skills:
        if re.search(r'\b' + re.escape(skill) + r'\b', text, re.I):
            candidate["skills"].append(skill)

    # Extract information under section headings
    sections = {
        "education": r"education|academic background|qualification",
        "experience": r"experience|work experience|employment history",
        "certifications": r"certifications|certificates",
        "projects": r"projects|academic projects"
    }

    current_section = None

    for line in lines:
        heading = line.lower().strip(": ")

        matched_section = None
        for section, pattern in sections.items():
            if re.fullmatch(pattern, heading):
                matched_section = section
                break

        if matched_section:
            current_section = matched_section
            continue

        if current_section:
            candidate[current_section].append(line)

    # Estimate years of experience when explicitly mentioned
    years = re.search(r'(\d+(?:\.\d+)?)\s*\+?\s*years?', text, re.I)
    if years:
        candidate["years_of_experience"] = float(years.group(1))

    # Identify missing information
    missing = []

    for field in ["name", "email", "phone"]:
        if not candidate[field]:
            missing.append(field.capitalize())

    for field in ["education", "skills", "experience"]:
        if not candidate[field]:
            missing.append(field.capitalize())

    candidate["missing_info"] = missing

    return candidate



def extract_resume_text(file_path):
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif extension == ".docx":
        document = Document(str(path))
        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    elif extension == ".txt":
        return path.read_text(encoding="utf-8")

    else:
        raise ValueError(f"Unsupported resume format: {extension}")


def parse_resume_file(file_path, candidate_id):
    try:
        text = extract_resume_text(file_path)
        return parse_resume_text(text, candidate_id)

    except Exception as error:
        candidate = empty_candidate(candidate_id)
        candidate["missing_info"].append(
            f"Resume could not be read: {type(error).__name__}"
        )
        return candidate


def parse_resume_files(file_paths):
    candidates = []

    for i, file_path in enumerate(file_paths, start=1):
        candidate_id = f"C{i:03d}"
        candidates.append(parse_resume_file(file_path, candidate_id))

    return candidates


def parse_resumes(resume_texts):
    candidates = []

    for i, text in enumerate(resume_texts, start=1):
        candidate_id = f"C{i:03d}"
        candidates.append(parse_resume_text(text, candidate_id))

    return candidates