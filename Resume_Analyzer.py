import streamlit as st
import os
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai

# Load environment variables
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Gemini Client
client = genai.Client(api_key=api_key)

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Analyzer")
st.write("Upload your resumes and get an AI-powered analysis.")

# -----------------------------
# Memory (so results don't disappear on rerun)
# -----------------------------
if "results" not in st.session_state:
    st.session_state.results = {}   # filename -> analysis text

# -----------------------------
# Resume Upload (multiple files now)
# -----------------------------
uploaded_files = st.file_uploader(
    "Upload your Resumes",
    type=["pdf"],
    accept_multiple_files=True
)

# -----------------------------
# Analyze Resumes
# -----------------------------
if uploaded_files:
    st.success(f"✅ {len(uploaded_files)} resume(s) uploaded successfully!")

    if st.button("🤖 Analyze Resumes"):
        for uploaded_file in uploaded_files:

            # Read PDF
            reader = PdfReader(uploaded_file)
            resume_text = ""
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    resume_text += text + "\n"

            print("Resume Characters:", len(resume_text))

            # -----------------------------
            # Gemini Prompt
            # -----------------------------
            prompt = f"""
You are an expert Resume Analyzer and Career Advisor.
Analyze the following resume carefully.
Resume:
{resume_text}
Provide the following:
1. Candidate Summary
2. Technical Skills
3. Soft Skills
4. Education
5. Work Experience
6. Projects
7. Strengths
8. Weaknesses
9. Missing or Recommended Skills
10. ATS Score out of 100
11. Resume Improvement Suggestions
Give the response in a clear and professional format.
"""

            # -----------------------------
            # Gemini
            # -----------------------------
            with st.spinner(f"🤖 AI is analyzing {uploaded_file.name}..."):
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

            # Save into memory, keyed by filename
            st.session_state.results[uploaded_file.name] = response.text

        st.success("✅ Resume Analysis Completed!")

# -----------------------------
# Display Results (pulled from memory)
# -----------------------------
if st.session_state.results:
    st.subheader("📊 Resume Analysis")

    for filename, analysis in st.session_state.results.items():
        st.markdown(f"### {filename}")
        st.write(analysis)
with st.sidebar:
    st.write("🔍 Session State Debug")
    st.json(dict(st.session_state))