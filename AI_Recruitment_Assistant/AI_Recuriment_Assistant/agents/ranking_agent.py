from agents.skill_matcher import match_candidate


def calculate_overall_score(match_result):
    """
    Calculate a transparent score using available evidence.
    """

    skill_score = match_result.get("skill_match_score")

    # For now, use required skill matching as the
    # only scored component until experience scoring
    # is agreed with the team.
    if skill_score is None:
        return None

    return round(skill_score, 2)


def rank_candidates(candidates, job_description):
    """
    Match and rank all candidates.
    """

    ranked_candidates = []

    for candidate in candidates:

        match_result = match_candidate(
            candidate,
            job_description
        )

        overall_score = calculate_overall_score(
            match_result
        )

        ranked_candidates.append({
            "candidate": candidate,
            "match_result": match_result,
            "overall_score": overall_score
        })

    # Candidates with unknown scores go last.
    ranked_candidates.sort(
        key=lambda item: (
            item["overall_score"] is not None,
            item["overall_score"] if item["overall_score"] is not None else -1,
            str(item["candidate"].get("candidate_id", ""))
        ),
        reverse=True
    )

    for position, item in enumerate(ranked_candidates, start=1):

        item["rank"] = position

        score = item["overall_score"]

        if score is None:
            item["ranking_reason"] = (
                "Ranking score unavailable because "
                "the job has no required skills."
            )
        else:
            item["ranking_reason"] = (
                f"Ranked based on a required skill "
                f"match score of {score}%."
            )

        item["score_breakdown"] = {
            "required_skill_match": score
        }

    return ranked_candidates


def rerank_candidates(candidates, updated_job_description):
    """
    Recalculate candidate scores after job changes.
    """

    return rank_candidates(
        candidates,
        updated_job_description
    )