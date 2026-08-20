import streamlit as st
from pypdf import PdfReader
from dotenv import load_dotenv
import google.generativeai as genai
import os
import json
import re

# ==============================
# Configuration
# ==============================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("❌ Gemini API key not found. Check your .env file.")
    st.stop()

genai.configure(api_key=api_key)

# ==============================
# Page Configuration
# ==============================

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🤖",
    layout="wide"
)

# ==============================
# Custom CSS
# ==============================

st.markdown("""
<style>

.main-title {
    font-size: 42px;
    font-weight: 700;
    text-align: center;
}

.subtitle {
    text-align: center;
    font-size: 18px;
    margin-bottom: 30px;
}

.score-card {
    padding: 25px;
    border-radius: 15px;
    border: 1px solid #ddd;
    text-align: center;
    margin-bottom: 25px;
}

.skill-card {
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #ddd;
    margin-bottom: 10px;
}

</style>
""", unsafe_allow_html=True)

# ==============================
# Header
# ==============================

st.markdown(
    '<div class="main-title">🤖 AI Resume Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Analyze your resume against a job description using AI'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# ==============================
# Upload Resume
# ==============================

st.subheader("📄 Upload Your Resume")

uploaded_file = st.file_uploader(
    "Upload your resume in PDF format",
    type=["pdf"]
)

if uploaded_file:

    # ==============================
    # Extract Resume Text
    # ==============================

    reader = PdfReader(uploaded_file)

    resume_text = ""

    for page in reader.pages:

        text = page.extract_text()

        if text:
            resume_text += text + "\n"

    if not resume_text.strip():

        st.error("❌ Could not extract text from this PDF.")
        st.stop()

    st.success("✅ Resume uploaded successfully!")

    with st.expander("📄 View Extracted Resume"):

        st.text_area(
            "Resume Content",
            resume_text,
            height=300
        )

    # ==============================
    # Job Description
    # ==============================

    st.subheader("💼 Job Description")

    job_description = st.text_area(
        "Paste the Job Description",
        height=220,
        placeholder="Paste the complete job description here..."
    )

    # ==============================
    # Analyze
    # ==============================

    if st.button(
        "🔍 Analyze Resume",
        use_container_width=True
    ):

        if not job_description.strip():

            st.warning(
                "⚠️ Please paste a Job Description first."
            )

            st.stop()

        # ==============================
        # Prompt
        # ==============================

        prompt = f"""
You are an expert technical recruiter.

Analyze the resume against the job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Return ONLY valid JSON.

Use exactly this structure:

{{
    "match_score": 0,
    "matching_skills": [],
    "missing_skills": [],
    "strengths": [],
    "weaknesses": [],
    "improvements": [],
    "interview_questions": [],
    "recommendation": ""
}}

Rules:

- match_score must be a number between 0 and 100.
- matching_skills must be a list of skills.
- missing_skills must be a list of skills.
- strengths must be a list.
- weaknesses must be a list.
- improvements must be a list.
- interview_questions must contain exactly 5 questions.
- recommendation must be a short paragraph.
- Do not include markdown.
- Do not include ```json.
"""

        # ==============================
        # AI Request
        # ==============================

        with st.spinner(
            "🤖 AI is analyzing your resume..."
        ):

            try:

                model = genai.GenerativeModel(
                    "gemini-3.6-flash"
                )

                response = model.generate_content(
                    prompt
                )

                ai_response = response.text.strip()

                # Remove accidental markdown
                ai_response = re.sub(
                    r"```json|```",
                    "",
                    ai_response
                ).strip()

                # Parse JSON
                analysis = json.loads(ai_response)

                # ==============================
                # Match Score
                # ==============================

                score = int(
                    analysis.get("match_score", 0)
                )

                st.divider()

                st.subheader("🎯 Resume Match")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Match Score",
                        f"{score}%"
                    )

                with col2:
                    st.metric(
                        "Matching Skills",
                        len(
                            analysis.get(
                                "matching_skills",
                                []
                            )
                        )
                    )

                with col3:
                    st.metric(
                        "Missing Skills",
                        len(
                            analysis.get(
                                "missing_skills",
                                []
                            )
                        )
                    )

                # Progress bar

                st.progress(
                    min(max(score, 0), 100)
                )

                # ==============================
                # Skills
                # ==============================

                col1, col2 = st.columns(2)

                with col1:

                    st.subheader(
                        "✅ Matching Skills"
                    )

                    for skill in analysis.get(
                        "matching_skills",
                        []
                    ):

                        st.markdown(
                            f"- **{skill}**"
                        )

                with col2:

                    st.subheader(
                        "❌ Missing Skills"
                    )

                    for skill in analysis.get(
                        "missing_skills",
                        []
                    ):

                        st.markdown(
                            f"- **{skill}**"
                        )

                # ==============================
                # Strengths
                # ==============================

                st.divider()

                st.subheader("💪 Resume Strengths")

                for item in analysis.get(
                    "strengths",
                    []
                ):

                    st.markdown(
                        f"- {item}"
                    )

                # ==============================
                # Weaknesses
                # ==============================

                st.subheader("⚠️ Resume Weaknesses")

                for item in analysis.get(
                    "weaknesses",
                    []
                ):

                    st.markdown(
                        f"- {item}"
                    )

                # ==============================
                # Improvements
                # ==============================

                st.subheader(
                    "💡 Improvement Suggestions"
                )

                for item in analysis.get(
                    "improvements",
                    []
                ):

                    st.markdown(
                        f"- {item}"
                    )

                # ==============================
                # Interview Questions
                # ==============================

                st.divider()

                st.subheader(
                    "🎤 Interview Questions"
                )

                for index, question in enumerate(
                    analysis.get(
                        "interview_questions",
                        []
                    ),
                    start=1
                ):

                    st.markdown(
                        f"**{index}. {question}**"
                    )

                # ==============================
                # Recommendation
                # ==============================

                st.subheader(
                    "📝 Final Recommendation"
                )

                st.info(
                    analysis.get(
                        "recommendation",
                        "No recommendation available."
                    )
                )

                # ==============================
                # Download Report
                # ==============================

                report = json.dumps(
                    analysis,
                    indent=4,
                    ensure_ascii=False
                )

                st.download_button(
                    label="📥 Download AI Report",
                    data=report,
                    file_name="AI_Resume_Analysis.json",
                    mime="application/json",
                    use_container_width=True
                )

            except json.JSONDecodeError:

                st.error(
                    "❌ AI returned an unexpected format."
                )

                st.code(ai_response)

            except Exception as e:

                st.error(
                    "❌ AI analysis failed."
                )

                st.code(str(e))