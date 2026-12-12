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


def normalize_heading(value):
    value = re.sub(r"[^a-z0-9 ]", " ", value.lower())
    return " ".join(value.split())


def extract_section(text, headings):
    lines = text.splitlines()
    extracted = []
    collecting = False

    all_headings = {
        "education",
        "academic details",
        "academic qualifications",
        "qualification",
        "qualifications",
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "internships",
        "skills",
        "technical skills",
        "key skills",
        "technical professional skills",
        "certifications",
        "certificates",
        "licenses",
        "projects",
        "personal projects",
        "academic projects",
        "achievements",
        "interests",
        "contact",
        "summary",
        "professional summary",
        "objective",
        "career objective",
        "profile"
    }

    normalized_headings = {
        normalize_heading(h) for h in headings
    }

    normalized_all_headings = {
        normalize_heading(h) for h in all_headings
    }

    for line in lines:
        clean_line = line.strip().strip(":").strip()
        normalized = normalize_heading(clean_line)

        if normalized in normalized_all_headings:
            collecting = normalized in normalized_headings
            continue

        if collecting and clean_line:
            # Remove test-data disclaimers
            if "test data only" in clean_line.lower():
                continue

            # Remove bullet points and numbering
            clean_line = re.sub(
                r"^[•\-*▪\d.)\s]+", "", clean_line
            ).strip()

            if clean_line:
                extracted.append(clean_line)

    return extracted


def parse_resume_text(text, candidate_id):
    candidate = empty_candidate(candidate_id)

    if not text or not text.strip():
        candidate["missing_info"].append(
            "Resume text is empty"
        )
        return candidate

    # Extract name
    first_line = text.strip().splitlines()[0].strip()

    if (
        len(first_line.split()) >= 2
        and re.fullmatch(r"[A-Za-z ]+", first_line)
    ):
        candidate["name"] = first_line
    else:
        candidate["missing_info"].append("Name")

    # Extract email
    email = re.search(
        r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}",
        text
    )

    if email:
        candidate["email"] = email.group()
    else:
        candidate["missing_info"].append("Email")

    # Extract phone
    phone = re.search(
        r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
        text
    )

    if phone:
        candidate["phone"] = phone.group()
    else:
        candidate["missing_info"].append("Phone")

    # Extract skills
    known_skills = [
        "Machine Learning",
        "Deep Learning",
        "Data Analysis",
        "Power BI",
        "JavaScript",
        "TensorFlow",
        "FastAPI",
        "Python",
        "Java",
        "C++",
        "C",
        "SQL",
        "Excel",
        "Tableau",
        "HTML",
        "CSS",
        "React",
        "Communication",
        "Leadership"
    ]

    for skill in known_skills:
        pattern = (
            r"(?<![A-Za-z0-9])"
            + re.escape(skill)
            + r"(?![A-Za-z0-9])"
        )

        if re.search(pattern, text, re.IGNORECASE):
            candidate["skills"].append(skill)

    # Extract education
    candidate["education"] = extract_section(
        text,
        {
            "education",
            "academic details",
            "academic qualifications",
            "qualification",
            "qualifications"
        }
    )

    # Extract experience
    candidate["experience"] = extract_section(
        text,
        {
            "experience",
            "work experience",
            "professional experience",
            "employment history",
            "internships"
        }
    )

    # Extract certifications
    candidate["certifications"] = extract_section(
        text,
        {
            "certifications",
            "certificates",
            "licenses"
        }
    )

    # Extract projects
    candidate["projects"] = extract_section(
        text,
        {
            "projects",
            "personal projects",
            "academic projects"
        }
    )

    # Extract years of experience
    years = re.search(
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+"
        r"(?:of\s+)?experience",
        text,
        re.IGNORECASE
    )

    if years:
        candidate["years_of_experience"] = float(
            years.group(1)
        )

    # Detect missing information
    fields = [
        ("Name", "name"),
        ("Email", "email"),
        ("Phone", "phone"),
        ("Skills", "skills"),
        ("Education", "education"),
        ("Experience", "experience"),
        ("Certifications", "certifications"),
        ("Projects", "projects")
    ]

    for label, key in fields:
        if not candidate[key]:
            if label not in candidate["missing_info"]:
                candidate["missing_info"].append(label)

    return candidate


def parse_resumes(resume_texts):
    candidates = []

    for i, text in enumerate(resume_texts, start=1):
        candidate_id = f"C{i:03d}"

        candidate = parse_resume_text(
            text,
            candidate_id
        )

        candidates.append(candidate)

    return candidates