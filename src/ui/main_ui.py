import streamlit as st
from datetime import datetime
import re
from src.services.resume_service import process_resume, process_cover_letter
from src.utils.file_utils import extract_text_from_file

def apply_custom_styles():
    """Apply custom CSS styles"""
    st.markdown("""
    <style>
        .main-header {
            font-size: 3rem;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 1rem;
        }
        .sub-header {
            font-size: 1.2rem;
            color: #666;
            text-align: center;
            margin-bottom: 2rem;
        }
        .feature-box {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 10px;
            margin: 1rem 0;
        }
    </style>
    """, unsafe_allow_html=True)

def main_ui():
    """Main UI for the ResumeCraft AI application"""
    # Apply custom styles
    apply_custom_styles()
    
    # Header
    st.markdown('<h1 class="main-header">📄 ResumeCraft AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-Powered Resume & Cover Letter Generator</p>', 
               unsafe_allow_html=True)
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Cover letter tone
        tone = st.selectbox(
            "Cover Letter Tone",
            ["professional", "approachable", "innovative"],
            help="Choose the tone for your cover letter"
        )
        
        # Resume type
        resume_type = st.selectbox(
            "Resume Type",
            ["full", "executive"],
            help="Full: Complete detailed resume\nExecutive: Concise 1-page version"
        )
        
        # Generate executive resume option
        generate_executive = st.checkbox("Generate Executive Summary (1-page)", value=False)
        
        st.markdown("---")
        st.markdown("**Features:**")
        st.markdown("• ATS Optimization")
        st.markdown("• Keyword Integration")
        st.markdown("• Custom Cover Letters")
        st.markdown("• Multiple Output Formats")
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📄 Upload Your Resume")
        resume_file = st.file_uploader(
            "Choose your resume file",
            type=['pdf', 'docx', 'txt'],
            help="Upload your base resume in PDF, DOCX, or TXT format"
        )
        
        resume_text = ""
        if resume_file is not None:
            file_type = resume_file.name.split('.')[-1].lower()
            with st.spinner("Extracting text from resume..."):
                resume_text = extract_text_from_file(resume_file, file_type)
            
            if resume_text:
                st.success("✅ Resume uploaded successfully!")
                with st.expander("Preview Resume Content"):
                    st.text_area("Resume Content", resume_text[:1000] + "...", height=200, disabled=True)
    
    with col2:
        st.subheader("💼 Job Description")
        jd_input_method = st.radio(
            "How would you like to provide the job description?",
            ["Paste Text", "Upload File"]
        )
        
        jd_text = ""
        if jd_input_method == "Paste Text":
            jd_text = st.text_area(
                "Paste the job description here",
                height=200,
                placeholder="Copy and paste the complete job description here..."
            )
        else:
            jd_file = st.file_uploader(
                "Upload job description file",
                type=['pdf', 'txt'],
                help="Upload the job description as PDF or TXT"
            )
            
            if jd_file is not None:
                file_type = jd_file.name.split('.')[-1].lower()
                with st.spinner("Extracting text from job description..."):
                    jd_text = extract_text_from_file(jd_file, file_type)
                
                if jd_text:
                    st.success("✅ Job description uploaded successfully!")
    
    # Process button
    if st.button("🚀 Generate Optimized Resume & Cover Letter", type="primary", use_container_width=True):
        if not resume_text:
            st.error("❌ Please upload your resume first!")
            return
        
        if not jd_text:
            st.error("❌ Please provide the job description!")
            return
        
        # Process the resume and generate documents
        try:
            # Process resume
            optimized_resume = process_resume(resume_text, jd_text, resume_type)
            
            # Generate cover letter
            cover_letter = process_cover_letter(resume_text, jd_text, tone)
            
            # Generate company name for filenames
            company_name = extract_company_name(jd_text)
            
            # Display results
            show_results(optimized_resume, cover_letter, jd_text, company_name, generate_executive)
            
        except Exception as e:
            st.error(f"❌ An error occurred: {str(e)}")

def extract_company_name(jd_text):
    """Extract company name from job description"""
    # Simple regex to find company name (look for patterns like "at Company Name" or "Company Name is hiring")
    patterns = [
        r'at\s+([A-Z][a-zA-Z0-9\s&,.-]+?)(?:\s+\([^)]+\))?\s+is',
        r'company[\s:]+([A-Z][a-zA-Z0-9\s&,.-]+?)(?:\s+\([^)]+\))?\s',
        r'about\s+([A-Z][a-zA-Z0-9\s&,.-]+?)(?:\s+\([^)]+\))?\s',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, jd_text, re.IGNORECASE)
        if match:
            company_name = match.group(1).strip()
            # Clean up the company name
            company_name = re.sub(r'[^\w\s-]', '', company_name).strip()
            company_name = re.sub(r'[-\s]+', '_', company_name)
            return company_name
    
    return "Company"

def show_results(optimized_resume, cover_letter, jd_text, company_name, generate_executive=False):
    """Display the generated documents and download options"""
    st.success("🎉 Your documents are ready!")
    
    # Create download section
    col1, col2 = st.columns(2)
    
    with col1:
        st.download_button(
            label="📄 Download ATS Resume",
            data=optimized_resume,
            file_name=f"ATS_Resume_{company_name}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
    
    with col2:
        st.download_button(
            label="💌 Download Cover Letter",
            data=cover_letter,
            file_name=f"Cover_Letter_{company_name}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
    
    # Show previews
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["📄 Optimized Resume", "💌 Cover Letter"])
    
    with tab1:
        st.text_area("Optimized Resume Preview", optimized_resume, height=400, disabled=True)
    
    with tab2:
        st.text_area("Cover Letter Preview", cover_letter, height=400, disabled=True)
