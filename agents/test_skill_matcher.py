from agents.skill_matcher import match_candidate

candidate = {
    "candidate_id": "C001",
    "skills": ["Python", "SQL", "Java"]
}

job_description = """
Python Developer
Required Skills:
Python, SQL, FastAPI, Machine Learning
"""

result = match_candidate(candidate, job_description)

print("Skill Matching Result:")
print(result)