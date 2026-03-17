import streamlit as st
import pandas as pd
from collections import Counter
from resume_parser import extract_text, extract_skills, embedding_score, skill_gap

# Page configuration
st.set_page_config(
    page_title="AI Resume Screener",
    page_icon="📄",
    layout="wide"
)

# Sidebar
st.sidebar.title("AI Resume Screener")
st.sidebar.write("Smart Resume Ranking System")
st.sidebar.header("How to Use")
st.sidebar.write("1️⃣ Paste Job Description")
st.sidebar.write("2️⃣ Upload Resume PDFs")
st.sidebar.write("3️⃣ View Candidate Ranking")

# Header
st.markdown("# AI Resume Screening System")
st.markdown("### Smart Resume Ranking for Recruiters")
st.write("Upload resumes and compare them with a job description.")

# Layout columns
col1, col2 = st.columns(2)

with col1:
    jd = st.text_area("📝 Paste Job Description", height=200)

with col2:
    uploaded_files = st.file_uploader(
        "📤 Upload Resume PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )

# Process resumes
if uploaded_files and jd:
    jd_skills = extract_skills(jd)
    results = []
    
    # Show JD skills
    if jd_skills:
        st.info(f"📋 Required skills found: {', '.join(jd_skills[:10])}" + 
                ("..." if len(jd_skills) > 10 else ""))
    
    # Progress bar
    progress_bar = st.progress(0)
    
    for i, file in enumerate(uploaded_files):
        # Update progress
        progress_bar.progress((i + 1) / len(uploaded_files))
        
        # Process resume
        text = extract_text(file)
        candidate_skills = extract_skills(text)
        score = embedding_score(text, jd)  # This returns rounded value from parser
        gap = skill_gap(candidate_skills, jd_skills)
        
        # Store results with formatted score
        results.append({
            "name": file.name,
            "score_value": score,  # For sorting
            "score": f"{score:.2f}%",  # FORCED 2 DECIMALS for display
            "skills_count": len(candidate_skills),
            "skills": candidate_skills,
            "missing_count": len(gap),
            "missing": gap
        })
    
    # Clear progress bar
    progress_bar.empty()
    
    # Sort by score (using the numeric value)
    results.sort(key=lambda x: x["score_value"], reverse=True)
    
    # Display results
    st.success(f"✅ Processed {len(results)} resumes")
    
    # Create DataFrame for display
    df_display = pd.DataFrame([
        {
            "Rank": i+1,
            "Candidate": r["name"],
            "Match Score": r["score"],  # This already has 2 decimals with % sign
            "Skills Found": r["skills_count"],
            "Missing Skills": r["missing_count"]
        }
        for i, r in enumerate(results)
    ])
    
    # Show rankings table
    st.subheader("🏆 Candidate Rankings")
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    # Show top candidate details
    if results:
        st.markdown("---")
        st.subheader("⭐ Top Candidate Details")
        top = results[0]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Candidate", top["name"])
            st.metric("Match Score", top["score"])  # Shows with 2 decimals
            st.metric("Skills Found", top["skills_count"])
        
        with col2:
            st.metric("Missing Skills", top["missing_count"])
            if top["missing"]:
                st.warning(f"**Skill Gaps:** {', '.join(top['missing'][:5])}")
            else:
                st.success("No skill gaps found!")
        
        # Show skills
        with st.expander("View All Skills"):
            if top["skills"]:
                st.write("**Found Skills:**")
                st.write(", ".join(top["skills"]))
            if top["missing"]:
                st.write("**Missing Skills:**")
                st.write(", ".join(top["missing"]))
    
    # Skill distribution chart
    st.markdown("---")
    st.subheader("📊 Skills Distribution")
    
    # Collect all skills
    all_skills = []
    for r in results:
        all_skills.extend(r["skills"])
    
    if all_skills:
        skill_count = Counter(all_skills)
        df_skills = pd.DataFrame(
            skill_count.most_common(10), 
            columns=["Skill", "Count"]
        )
        st.bar_chart(df_skills.set_index("Skill"))
    else:
        st.info("No skills found in resumes")