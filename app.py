import streamlit as st
import pandas as pd
from io import BytesIO
from pypdf import PdfReader
from docx import Document

from agents.resume_parser import parse_resumes
from agents.ranking_agent import rank_candidates, rerank_candidates


st.set_page_config(
    page_title="AI Recruitment Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Recruitment Assistant")
st.subheader("Smart Resume Screening and Candidate Evaluation")

# Initialize session state
if "candidates" not in st.session_state:
    st.session_state["candidates"] = []

if "ranked_candidates" not in st.session_state:
    st.session_state["ranked_candidates"] = []

if "active_job_description" not in st.session_state:
    st.session_state["active_job_description"] = ""


st.divider()

# 1. Job Description
st.header("1. Job Description")

job_description = st.text_area(
    "Enter the job description",
    height=180,
    placeholder="Enter job role, required skills, qualifications and experience..."
)

st.divider()

# 2. Resume Upload
st.header("2. Upload Resumes")

uploaded_files = st.file_uploader(
    "Upload 10–20 candidate resumes",
    type=["pdf", "docx"],
    accept_multiple_files=True
)

if uploaded_files:

    if len(uploaded_files) < 10:
        st.warning("Please upload at least 10 resumes.")

    elif len(uploaded_files) > 20:
        st.error("Maximum 20 resumes are allowed.")

    else:
        st.success(
            f"{len(uploaded_files)} resumes uploaded successfully!"
        )

    with st.expander("View uploaded resumes"):
        for uploaded_file in uploaded_files:
            st.write("📄", uploaded_file.name)


st.divider()

# 3. Candidate Analysis
st.header("3. Candidate Analysis")

if st.button("🚀 Analyze Candidates", type="primary"):

    if not job_description.strip():
        st.warning("Please enter a job description.")

    elif not uploaded_files:
        st.warning("Please upload resumes.")

    elif len(uploaded_files) < 10 or len(uploaded_files) > 20:
        st.warning("Please upload between 10 and 20 resumes.")

    else:

        resume_texts = []
        file_names = []
        extraction_errors = []

        # Extract text from PDF and DOCX
        for uploaded_file in uploaded_files:

            try:
                file_bytes = BytesIO(uploaded_file.getvalue())

                if uploaded_file.name.lower().endswith(".pdf"):

                    reader = PdfReader(file_bytes)

                    text = "\n".join(
                        page.extract_text() or ""
                        for page in reader.pages
                    )

                elif uploaded_file.name.lower().endswith(".docx"):

                    document = Document(file_bytes)

                    text = "\n".join(
                        paragraph.text
                        for paragraph in document.paragraphs
                    )

                else:
                    continue

                resume_texts.append(text)
                file_names.append(uploaded_file.name)

            except Exception as error:

                extraction_errors.append(
                    f"{uploaded_file.name}: {error}"
                )

        # Show extraction errors
        if extraction_errors:

            st.warning("Some resumes could not be read:")

            for error in extraction_errors:
                st.write(error)

        if resume_texts:

            try:
                # Member 2: Resume parser
                candidates = parse_resumes(resume_texts)

                # Associate original filenames
                for candidate, filename in zip(candidates, file_names):
                    candidate["file_name"] = filename

                # Member 3: Ranking agent
                ranked_candidates = rank_candidates(
                    candidates,
                    job_description
                )

                st.session_state["candidates"] = candidates

                st.session_state["ranked_candidates"] = ranked_candidates

                st.session_state["active_job_description"] = job_description

                st.success(
                    f"Successfully processed {len(candidates)} resumes!"
                )

                st.success("Candidate ranking completed successfully!")

            except Exception as error:
                st.error(f"Analysis failed: {error}")

        else:
            st.error("No resume text could be extracted.")


# Retrieve saved results
candidates = st.session_state["candidates"]

ranked_candidates = st.session_state["ranked_candidates"]


# 4. Extracted Candidate Information
st.divider()

st.header("4. Extracted Candidate Information")

if candidates:

    display_data = []

    for candidate in candidates:

        display_data.append({
            "Candidate ID": candidate.get("candidate_id"),
            "Name": candidate.get("name"),
            "Email": candidate.get("email"),
            "Phone": candidate.get("phone"),
            "Skills": ", ".join(candidate.get("skills", [])),
            "Missing Information": ", ".join(
                candidate.get("missing_info", [])
            )
        })

    st.dataframe(
        pd.DataFrame(display_data),
        use_container_width=True
    )

else:
    st.info("Candidate information will appear here after analysis.")


# 5. Candidate Ranking
st.divider()

st.header("5. Candidate Ranking")

if ranked_candidates:

    ranking_data = []

    for item in ranked_candidates:

        candidate = item["candidate"]
        match_result = item["match_result"]

        ranking_data.append({

            "Rank": item["rank"],

            "Candidate ID": candidate.get("candidate_id"),

            "Candidate Name": (
                candidate.get("name")
                or candidate.get("file_name")
            ),

            "Match Score (%)": item["overall_score"],

            "Matched Skills": ", ".join(
                match_result.get("matched_skills", [])
            ),

            "Missing Skills": ", ".join(
                match_result.get("missing_skills", [])
            ),

            "Ranking Reason": item["ranking_reason"]
        })

    st.dataframe(
        pd.DataFrame(ranking_data),
        use_container_width=True
    )

    st.subheader("Ranking Summary")

    for item in ranked_candidates:

        candidate = item["candidate"]
        match_result = item["match_result"]

        candidate_name = (
            candidate.get("name")
            or candidate.get("file_name")
        )

        with st.expander(
            f'Rank {item["rank"]} - {candidate_name}'
        ):

            st.write(
                "**Overall Score:**",
                (
                    f'{item["overall_score"]}%'
                    if item["overall_score"] is not None
                    else "Unavailable"
                )
            )

            st.write(
                "**Matched Skills:**",
                ", ".join(match_result.get("matched_skills", []))
            )

            st.write(
                "**Missing Skills:**",
                ", ".join(match_result.get("missing_skills", []))
            )

            st.write(
                "**Ranking Explanation:**",
                item["ranking_reason"]
            )

else:
    st.info("Ranked candidates will appear here after analysis.")


# 6. Individual Candidate Reports
st.divider()

st.header("6. Individual Candidate Reports")

if candidates:

    selected_candidate = st.selectbox(
        "Select a candidate",
        candidates,
        format_func=lambda candidate: (
            f'{candidate.get("candidate_id")} - '
            f'{candidate.get("name") or candidate.get("file_name")}'
        )
    )

    st.write(
        "**Resume:**",
        selected_candidate.get("file_name")
    )

    st.write(
        "**Name:**",
        selected_candidate.get("name")
    )

    st.write(
        "**Email:**",
        selected_candidate.get("email")
    )

    st.write(
        "**Phone:**",
        selected_candidate.get("phone")
    )

    st.write(
        "**Skills:**",
        ", ".join(selected_candidate.get("skills", []))
    )

    st.write(
        "**Education:**",
        selected_candidate.get("education", [])
    )

    st.write(
        "**Experience:**",
        selected_candidate.get("experience", [])
    )

    st.write(
        "**Certifications:**",
        selected_candidate.get("certifications", [])
    )

    st.write(
        "**Projects:**",
        selected_candidate.get("projects", [])
    )

else:
    st.info("Individual candidate details will appear here.")


# 7. Missing Information
st.divider()

st.header("7. Missing Information")

if candidates:

    for candidate in candidates:

        with st.expander(
            f'{candidate.get("candidate_id")} - '
            f'{candidate.get("name") or candidate.get("file_name")}'
        ):

            missing_info = candidate.get("missing_info", [])

            if missing_info:

                for item in missing_info:
                    st.write("⚠️", item)

            else:
                st.success("No missing information detected.")

else:
    st.info("Missing information will appear here after analysis.")


# 8. Update Job Requirements and Rerank
st.divider()

st.header("8. Update Job Requirements")

updated_requirements = st.text_area(
    "Enter updated job requirements",
    placeholder="Add or modify required skills and qualifications..."
)

if st.button("🔄 Rerank Candidates"):

    if not updated_requirements.strip():

        st.warning("Please enter updated requirements.")

    elif not candidates:

        st.warning("Please analyze candidates before reranking.")

    else:

        try:

            # Member 3: Recalculate rankings
            updated_rankings = rerank_candidates(
                candidates,
                updated_requirements
            )

            st.session_state["ranked_candidates"] = updated_rankings

            st.session_state["active_job_description"] = updated_requirements

            st.success(
                "Candidates successfully reranked using updated requirements!"
            )

            st.rerun()

        except Exception as error:

            st.error(f"Reranking failed: {error}")


st.divider()

st.caption(
    "AI Recruitment Assistant | AI Agent Arena Competition"
)