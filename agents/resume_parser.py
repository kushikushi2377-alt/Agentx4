import re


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

    if not text or not text.strip():
        candidate["missing_info"].append("Resume text is empty")
        return candidate

    # Extract name
    first_line = text.strip().splitlines()[0].strip()

    if len(first_line.split()) >= 2 and re.fullmatch(r"[A-Za-z ]+", first_line):
        candidate["name"] = first_line
    else:
        candidate["missing_info"].append("Name")

    # Extract skills
    known_skills = [
        "Python", "Java", "C", "C++", "SQL",
        "Machine Learning", "Deep Learning",
        "Data Analysis", "Excel", "Power BI",
        "Tableau", "HTML", "CSS", "JavaScript",
        "React", "FastAPI", "TensorFlow",
        "Communication", "Leadership"
    ]

    for skill in known_skills:
        if re.search(r"\b" + re.escape(skill) + r"\b", text, re.IGNORECASE):
            candidate["skills"].append(skill)

    # Extract email
    email = re.search(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}', text)

    if email:
        candidate["email"] = email.group()
    else:
        candidate["missing_info"].append("Email")

    # Extract phone
    phone = re.search(r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)', text)

    if phone:
        candidate["phone"] = phone.group()
    else:
        candidate["missing_info"].append("Phone")

    # Detect missing information
    if not candidate["skills"]:
        candidate["missing_info"].append("Skills")

    if not candidate["education"]:
        candidate["missing_info"].append("Education")

    if not candidate["experience"]:
        candidate["missing_info"].append("Experience")

    return candidate


def parse_resumes(resume_texts):
    candidates = []

    for i, text in enumerate(resume_texts, start=1):
        candidate_id = f"C{i:03d}"
        candidate = parse_resume_text(text, candidate_id)
        candidates.append(candidate)

    return candidates