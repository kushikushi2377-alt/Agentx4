import re


def extract_required_skills(job_description):
    """
    Extract required skills from the job description.
    """

    known_skills = [
        "Python", "Java", "C", "C++", "SQL",
        "Machine Learning", "Deep Learning",
        "Data Analysis", "Excel", "Power BI",
        "Tableau", "HTML", "CSS", "JavaScript",
        "React", "FastAPI", "TensorFlow",
        "Communication", "Leadership"
    ]

    required_skills = []

    for skill in known_skills:
        if re.search(
            r"\b" + re.escape(skill) + r"\b",
            job_description,
            re.IGNORECASE
        ):
            required_skills.append(skill)

    return required_skills


def match_candidate(candidate, job_description):
    """
    Compare candidate skills with job requirements.
    """

    required_skills = extract_required_skills(job_description)

    candidate_skills = candidate.get("skills", [])

    matched_skills = [
        skill for skill in required_skills
        if any(
            skill.lower() == candidate_skill.lower()
            for candidate_skill in candidate_skills
        )
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in matched_skills
    ]

    if not required_skills:
        score = None
    else:
        score = round(
            (len(matched_skills) / len(required_skills)) * 100,
            2
        )

    return {
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "skill_match_score": score
    }