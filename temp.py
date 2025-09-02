import streamlit as st
import ollama
import PyPDF2
import docx
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
import io
import re
import time
import os
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="ResumeCraft AI",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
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
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #c3e6cb;
    }
</style>
""", unsafe_allow_html=True)

class ResumeCraftAI:
    def __init__(self):
        self.model = "llama3.2"
        
    def check_ollama_connection(self):
        """Check if Ollama is running and Llama 3.2 is available"""
        try:
            models = ollama.list()
            model_names = [model['name'] for model in models['models']]
            if any('llama3.2' in name for name in model_names):
                return True, "Connected to Ollama with Llama 3.2"
            else:
                return False, "Llama 3.2 not found. Please install it with: ollama pull llama3.2"
        except Exception as e:
            return False, f"Ollama connection failed: {str(e)}"
    
    def extract_text_from_file(self, file, file_type):
        """Extract text from uploaded files"""
        try:
            if file_type == "pdf":
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return text
            elif file_type == "docx":
                doc = docx.Document(file)
                text = ""
                for paragraph in doc.paragraphs:
                    text += paragraph.text + "\n"
                return text
            else:  # txt
                return str(file.read(), "utf-8")
        except Exception as e:
            st.error(f"Error extracting text: {str(e)}")
            return ""
    
    def extract_keywords_from_jd(self, jd_text):
        """Extract keywords from job description"""
        prompt = f"""
        Analyze the following job description and extract:
        1. Key technical skills and tools
        2. Required qualifications
        3. Important keywords for ATS optimization
        4. Company name (if mentioned)
        5. Job role/title
        
        Job Description:
        {jd_text}
        
        Please format your response as:
        KEYWORDS: [comma-separated list]
        SKILLS: [comma-separated list]
        QUALIFICATIONS: [comma-separated list]
        COMPANY: [company name]
        ROLE: [job title]
        """
        
        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'user', 'content': prompt}
            ])
            return response['message']['content']
        except Exception as e:
            st.error(f"Error extracting keywords: {str(e)}")
            return ""
    
    def optimize_resume(self, resume_text, jd_analysis, resume_type="full"):
        """Optimize resume based on job description"""
        prompt = f"""
        You are an expert resume writer and ATS optimization specialist. 
        
        Task: Rewrite the following resume to be optimized for this job description analysis:
        
        JD ANALYSIS:
        {jd_analysis}
        
        ORIGINAL RESUME:
        {resume_text}
        
        Requirements:
        1. Keep ALL original achievements and experiences intact
        2. Incorporate relevant keywords from the JD analysis naturally
        3. Ensure ATS compatibility (use standard section headers)
        4. Match the tone and language style of the job description
        5. Highlight relevant skills and experiences that match the role
        6. {"Create a concise 1-page version" if resume_type == "executive" else "Maintain full detailed format"}
        
        Format the optimized resume with clear sections:
        - Contact Information
        - Professional Summary
        - Core Skills
        - Professional Experience
        - Education
        - Additional relevant sections
        
        Return only the optimized resume content, ready for ATS systems.
        """
        
        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'user', 'content': prompt}
            ])
            return response['message']['content']
        except Exception as e:
            st.error(f"Error optimizing resume: {str(e)}")
            return ""
    
    def generate_cover_letter(self, resume_text, jd_analysis, tone="professional"):
        """Generate personalized cover letter"""
        tone_instructions = {
            "professional": "Use a professional, formal tone",
            "approachable": "Use a warm, approachable tone while maintaining professionalism",
            "innovative": "Use a creative, innovative tone that shows personality"
        }
        
        prompt = f"""
        You are an expert cover letter writer. Generate a compelling cover letter based on:
        
        JD ANALYSIS:
        {jd_analysis}
        
        CANDIDATE'S RESUME:
        {resume_text}
        
        Instructions:
        1. {tone_instructions.get(tone, tone_instructions["professional"])}
        2. Address the specific company and role mentioned in the JD analysis
        3. Highlight 3-4 key achievements from the resume that align with the job requirements
        4. Show understanding of the company's needs based on the job description
        5. Include a strong opening and compelling closing
        6. Keep it to one page (3-4 paragraphs)
        7. Make it personal and specific, not generic
        
        Format as a professional business letter with:
        [Date]
        [Company Name]
        [Address placeholder]
        
        Dear Hiring Manager,
        
        [Letter content]
        
        Sincerely,
        [Candidate Name]
        """
        
        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'user', 'content': prompt}
            ])
            return response['message']['content']
        except Exception as e:
            st.error(f"Error generating cover letter: {str(e)}")
            return ""
    
    def create_docx_document(self, content, doc_type="resume"):
        """Create a Word document from text content"""
        doc = Document()
        
        # Add title based on document type
        if doc_type == "resume":
            title = doc.add_heading('Resume', 0)
        else:
            title = doc.add_heading('Cover Letter', 0)
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        # Add content
        paragraphs = content.split('\n\n')
        for paragraph in paragraphs:
            if paragraph.strip():
                # Check if it's a heading (starts with uppercase and short)
                if len(paragraph) < 50 and paragraph.strip().isupper():
                    doc.add_heading(paragraph.strip(), level=1)
                elif paragraph.startswith('•') or paragraph.startswith('-'):
                    p = doc.add_paragraph(paragraph.strip(), style='List Bullet')
                else:
                    doc.add_paragraph(paragraph.strip())
        
        # Save to bytes
        doc_bytes = io.BytesIO()
        doc.save(doc_bytes)
        doc_bytes.seek(0)
        
        return doc_bytes

def main():
    # Initialize the app
    app = ResumeCraftAI()
    
    # Header
    st.markdown('<h1 class="main-header">📄 ResumeCraft AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-Powered Resume & Cover Letter Generator</p>', unsafe_allow_html=True)
    
    # Check Ollama connection
    is_connected, connection_msg = app.check_ollama_connection()
    if is_connected:
        st.success(f"✅ {connection_msg}")
    else:
        st.error(f"❌ {connection_msg}")
        st.stop()
    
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
                resume_text = app.extract_text_from_file(resume_file, file_type)
            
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
                    jd_text = app.extract_text_from_file(jd_file, file_type)
                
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
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Step 1: Extract keywords from JD
            status_text.text("🔍 Analyzing job description...")
            progress_bar.progress(25)
            jd_analysis = app.extract_keywords_from_jd(jd_text)
            
            # Step 2: Optimize resume
            status_text.text("📝 Optimizing resume for ATS...")
            progress_bar.progress(50)
            optimized_resume = app.optimize_resume(resume_text, jd_analysis, resume_type)
            
            # Step 3: Generate cover letter
            status_text.text("💌 Generating personalized cover letter...")
            progress_bar.progress(75)
            cover_letter = app.generate_cover_letter(resume_text, jd_analysis, tone)
            
            # Step 4: Create documents
            status_text.text("📄 Creating downloadable documents...")
            progress_bar.progress(90)
            
            # Generate company name for filenames
            company_match = re.search(r'COMPANY:\s*([^\n]+)', jd_analysis)
            company_name = company_match.group(1).strip() if company_match else "Company"
            company_name = re.sub(r'[^\w\s-]', '', company_name).strip()
            company_name = re.sub(r'[-\s]+', '_', company_name)
            
            progress_bar.progress(100)
            status_text.text("✅ Generation complete!")
            
            # Display results
            st.success("🎉 Your documents are ready!")
            
            # Create download section
            col1, col2, col3 = st.columns(3)
            
            with col1:
                resume_doc = app.create_docx_document(optimized_resume, "resume")
                st.download_button(
                    label="📄 Download ATS Resume",
                    data=resume_doc.getvalue(),
                    file_name=f"ATS_Resume_{company_name}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )
            
            with col2:
                cover_letter_doc = app.create_docx_document(cover_letter, "cover_letter")
                st.download_button(
                    label="💌 Download Cover Letter",
                    data=cover_letter_doc.getvalue(),
                    file_name=f"Cover_Letter_{company_name}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )
            
            with col3:
                if generate_executive:
                    executive_resume = app.optimize_resume(resume_text, jd_analysis, "executive")
                    executive_doc = app.create_docx_document(executive_resume, "resume")
                    st.download_button(
                        label="👔 Download Executive Resume",
                        data=executive_doc.getvalue(),
                        file_name=f"Executive_Resume_{company_name}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    )
            
            # Show previews
            st.markdown("---")
            
            tab1, tab2, tab3 = st.tabs(["📄 Optimized Resume", "💌 Cover Letter", "🔍 JD Analysis"])
            
            with tab1:
                st.text_area("Optimized Resume Preview", optimized_resume, height=400, disabled=True)
            
            with tab2:
                st.text_area("Cover Letter Preview", cover_letter, height=400, disabled=True)
            
            with tab3:
                st.text_area("Job Description Analysis", jd_analysis, height=400, disabled=True)
        
        except Exception as e:
            st.error(f"❌ An error occurred: {str(e)}")
            progress_bar.empty()
            status_text.empty()

if __name__ == "__main__":
    main()