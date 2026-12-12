from agents.ranking_agent import rank_candidates

candidates = [
    {
        "candidate_id": "C001",
        "name": "Arjun",
        "skills": ["Python", "SQL"]
    },
    {
        "candidate_id": "C002",
        "name": "Priya",
        "skills": ["Python", "SQL", "FastAPI", "Machine Learning"]
    },
    {
        "candidate_id": "C003",
        "name": "Rahul",
        "skills": ["Python", "Java"]
    }
]

job_description = """
Python Developer

Required Skills:
Python, SQL, FastAPI, Machine Learning
"""

ranked_candidates = rank_candidates(
    candidates,
    job_description
)

print("\nCANDIDATE RANKING RESULTS")

for item in ranked_candidates:
    candidate = item["candidate"]

    print("---------------------------")
    print("Rank:", item["rank"])
    print("Name:", candidate["name"])
    print("Score:", item["overall_score"])
    print("Matched Skills:", item["match_result"]["matched_skills"])
    print("Missing Skills:", item["match_result"]["missing_skills"])
    print("Reason:", item["ranking_reason"])