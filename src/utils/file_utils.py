import PyPDF2
import docx
import re
from io import BytesIO
from typing import Optional

def extract_text_from_file(file, file_type):
    """
    Extract text from different file types
    
    Args:
        file: File object or path
        file_type: Type of file (pdf, docx, txt)
        
    Returns:
        str: Extracted text
    """
    try:
        if file_type == "pdf":
            return extract_text_from_pdf(file)
        elif file_type == "docx":
            return extract_text_from_docx(file)
        elif file_type == "txt":
            if hasattr(file, 'read'):
                return file.read().decode('utf-8')
            return file
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    except Exception as e:
        raise Exception(f"Error extracting text from {file_type} file: {str(e)}")

def extract_text_from_pdf(file):
    """Extract text from PDF file"""
    try:
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise Exception(f"Error reading PDF: {str(e)}")

def extract_text_from_docx(file):
    """Extract text from DOCX file"""
    try:
        doc = docx.Document(file)
        return "\n".join([paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()])
    except Exception as e:
        raise Exception(f"Error reading DOCX: {str(e)}")

def create_word_document(content, title="Resume"):
    """
    Create a professional Word document from text content
    
    Args:
        content (str): Text content
        title (str): Document title (used for filename only)
        
    Returns:
        BytesIO: In-memory Word document with professional formatting
    """
    doc = docx.Document()
    
    # Set document styles
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = docx.shared.Pt(11)
    
    # Set page margins (1 inch = 914400 twips)
    sections = doc.sections
    for section in sections:
        section.top_margin = docx.shared.Inches(0.7)
        section.bottom_margin = docx.shared.Inches(0.7)
        section.left_margin = docx.shared.Inches(0.7)
        section.right_margin = docx.shared.Inches(0.7)
    
    # Process content line by line
    for line in content.split('\n'):
        line = line.strip()
        if not line:
            continue
            
        # Detect section headers (lines in ALL CAPS or followed by a colon)
        if line.isupper() or line.endswith(':'):
            if line.endswith(':'):
                line = line[:-1]  # Remove the colon
            # Add section header with formatting
            p = doc.add_paragraph()
            p.paragraph_format.space_after = docx.shared.Pt(6)
            run = p.add_run(line.upper())
            run.bold = True
            run.font.size = docx.shared.Pt(12)
        # Detect bullet points
        elif line.strip().startswith(('•', '-', '*')):
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.left_indent = docx.shared.Inches(0.3)
            p.paragraph_format.space_after = docx.shared.Pt(2)
            p.add_run(line[1:].strip())
        # Detect dates (MM/YYYY format)
        elif re.match(r'\d{1,2}/\d{4}', line):
            p = doc.add_paragraph()
            p.paragraph_format.space_after = docx.shared.Pt(8)
            run = p.add_run(line)
            run.italic = True
        # Assume it's a regular paragraph
        else:
            p = doc.add_paragraph(line)
            p.paragraph_format.space_after = docx.shared.Pt(6)
    
    # Add page numbers to footer
    section = doc.sections[0]
    footer = section.footer
    paragraph = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    paragraph.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_field('PAGE', None, 'PAGE \* MERGEFORMAT')
    
    # Save to BytesIO
    doc_io = BytesIO()
    doc.save(doc_io)
    doc_io.seek(0)
    
    return doc_io
