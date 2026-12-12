def generate_report(candidate, match_result, rank):
    """Generate an individual candidate evaluation report."""

    report = []

    report.append("CANDIDATE EVALUATION REPORT")
    report.append("=" * 35)

    report.append(
        f"Candidate ID: {candidate.get('candidate_id', 'Unknown')}"
    )

    report.append(
        f"Name: {candidate.get('name') or 'Not provided'}"
    )

    report.append(
        f"Email: {candidate.get('email') or 'Not provided'}"
    )

    report.append(
        f"Phone: {candidate.get('phone') or 'Not provided'}"
    )

    report.append("\nMATCHED SKILLS:")
    report.append(
        ", ".join(match_result.get("matched_skills", [])) or "None found"
    )

    report.append("\nMISSING REQUIRED SKILLS:")
    report.append(
        ", ".join(match_result.get("missing_required_skills", []))
        or "None"
    )

    report.append("\nRELEVANT EXPERIENCE:")
    report.append(
        str(match_result.get("relevant_experience", []))
    )

    report.append("\nUNMATCHED EXPERIENCE:")
    report.append(
        str(match_result.get("unmatched_experience", []))
    )

    report.append("\nMISSING INFORMATION:")
    report.append(
        ", ".join(match_result.get("missing_information", []))
        or "None"
    )

    report.append("\nSKILL MATCH SCORE:")
    report.append(
        str(match_result.get("skill_match_score"))
        + ("%" if match_result.get("skill_match_score") is not None else "")
    )

    report.append(f"\nCANDIDATE RANK: {rank}")

    report.append(
        "\nOVERALL EVALUATION: "
        "Based on the available resume evidence and job requirements."
    )

    report.append(
        "\nLIMITATION: This score measures documented skill matches. "
        "It does not prove a candidate's complete ability."
    )

    return "\n".join(report)