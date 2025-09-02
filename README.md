# ATS Resume Builder

A powerful AI-powered application that helps you optimize your resume for Applicant Tracking Systems (ATS) and generate tailored cover letters using the Llama 3.2 model via Ollama.

## ✨ Features

- **Resume Optimization**: Tailor your resume for specific job descriptions
- **ATS Compatibility**: Ensure your resume passes through automated screening systems
- **Cover Letter Generation**: Create personalized cover letters in different tones
- **Multiple File Formats**: Supports PDF, DOCX, and TXT file formats
- **User-Friendly Interface**: Intuitive web interface built with Streamlit

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- [Ollama](https://ollama.ai/) installed and running
- Llama 3.2 model (will be pulled automatically)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/ats-resume-builder.git
   cd ats-resume-builder
   ```

2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the Ollama server (in a separate terminal):
   ```bash
   ollama serve
   ```

5. Pull the Llama 3.2 model (if not already installed):
   ```bash
   ollama pull llama3:latest
   ```

## 🏃‍♂️ Running the Application

1. Start the Streamlit application:
   ```bash
   streamlit run app.py
   ```

2. Open your web browser and navigate to `http://localhost:8501`

3. Follow the on-screen instructions to upload your resume and job description

## 🛠️ How It Works

1. **Upload Your Resume**: Upload your existing resume in PDF, DOCX, or TXT format
2. **Provide Job Description**: Either paste the job description or upload a file
3. **Configure Settings**: Choose the tone for your cover letter and resume type
4. **Generate**: Click the button to generate your optimized resume and cover letter
5. **Download**: Get your ATS-optimized documents in Word format

## 📂 Project Structure

```
ats-resume-builder/
├── app.py                 # Main application entry point
├── requirements.txt       # Python dependencies
├── README.md              # This file
└── src/
    ├── __init__.py        # Makes src a Python package
    ├── services/          # Business logic
    │   ├── __init__.py
    │   └── resume_service.py
    └── utils/             # Utility functions
        ├── __init__.py
        ├── file_utils.py  # File handling utilities
        └── ollama_utils.py # Ollama API utilities
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) for providing the Llama 3.2 model
- [Streamlit](https://streamlit.io/) for the web interface
- [python-docx](https://python-docx.readthedocs.io/) for Word document generation
