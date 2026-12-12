import re


def normalize_text(text):
    """Convert text into lowercase standard format."""
    return " ".join(str(text).lower().strip().split())


def detect_missing_information(candidate):
    """Find unavailable candidate information."""

    missing = list(candidate.get("missing_info") or [])

    fields = [
        "email",
        "phone",
        "education",
        "years_of_experience"
    ]

    for field in fields:
        value = candidate.get(field)

        if value is None or value == "" or value == []:
            if field not in missing:
                missing.append(field)

    return missing


def get_experience_text(item):
    """Convert experience details into searchable text."""

    if isinstance(item, str):
        return item

    if isinstance(item, dict):
        return " ".join(
            str(value)
            for value in item.values()
            if value is not None
        )

    return ""


def match_candidate(candidate, job_description):
    """
    Match candidate skills with job requirements.
    """

    required_skills = job_description.get(
        "required_skills", []
    ) or []

    preferred_skills = job_description.get(
        "preferred_skills", []
    ) or []

    aliases = job_description.get(
        "skill_aliases", {}
    ) or {}

    experience_keywords = job_description.get(
        "relevant_experience_keywords", []
    ) or []

    candidate_skills = candidate.get("skills", []) or []

    normalized_skills = {
        normalize_text(skill)
        for skill in candidate_skills
        if isinstance(skill, str)
    }

    matched_skills = []
    missing_required_skills = []

    # Check required skills
    for skill in required_skills:

        alternatives = [normalize_text(skill)]

        alternatives.extend(
            normalize_text(alias)
            for alias in aliases.get(skill, [])
        )

        if any(item in normalized_skills for item in alternatives):
            matched_skills.append(skill)
        else:
            missing_required_skills.append(skill)

    # Calculate skill score
    if required_skills:
        skill_score = round(
            len(matched_skills) / len(required_skills) * 100,
            2
        )
    else:
        skill_score = None

    # Check preferred skills separately
    matched_preferred_skills = []

    for skill in preferred_skills:

        alternatives = [normalize_text(skill)]

        alternatives.extend(
            normalize_text(alias)
            for alias in aliases.get(skill, [])
        )

        if any(item in normalized_skills for item in alternatives):
            matched_preferred_skills.append(skill)

    # Experience analysis
    relevant_experience = []
    unmatched_experience = []

    experience = candidate.get("experience", []) or []

    keywords = [
        normalize_text(word)
        for word in experience_keywords
    ]

    for item in experience:

        text = normalize_text(get_experience_text(item))

        found_keywords = [
            word for word in keywords
            if re.search(
                r"(?<!\w)" + re.escape(word) + r"(?!\w)",
                text
            )
        ]

        if found_keywords:
            relevant_experience.append({
                "details": item,
                "matched_keywords": found_keywords
            })
        else:
            unmatched_experience.append(item)

    # Missing information
    missing_information = detect_missing_information(candidate)

    return {
        "candidate_id": candidate.get("candidate_id"),
        "matched_skills": matched_skills,
        "missing_required_skills": missing_required_skills,
        "skill_match_score": skill_score,
        "matched_preferred_skills": matched_preferred_skills,
        "relevant_experience": relevant_experience,
        "irrelevant_experience": [],
        "unmatched_experience": unmatched_experience,
        "missing_information": missing_information
    }