from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import io
from typing import Optional


class CVGenerator:
    """Generate downloadable CV files"""
    
    @staticmethod
    def create_docx_from_text(cv_text: str, filename: str = "improved_cv.docx") -> bytes:
        """Convert CV text to DOCX format"""
        doc = Document()
        
        # Set up document margins
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(0.5)
            section.bottom_margin = Inches(0.5)
            section.left_margin = Inches(0.75)
            section.right_margin = Inches(0.75)
        
        # Split CV text into lines
        lines = cv_text.split('\n')
        
        current_section = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect headers (lines that are likely section headers)
            if CVGenerator._is_section_header(line):
                # Add section header
                heading = doc.add_heading(line, level=2)
                heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
                current_section = line.lower()
            else:
                # Add regular paragraph
                if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                    # Bullet point
                    p = doc.add_paragraph(line[1:].strip(), style='List Bullet')
                else:
                    # Regular paragraph
                    p = doc.add_paragraph(line)
                    
                    # If this looks like contact info, center it
                    if current_section is None and any(indicator in line.lower() 
                        for indicator in ['email', '@', 'phone', 'linkedin', 'github']):
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Save to bytes
        doc_bytes = io.BytesIO()
        doc.save(doc_bytes)
        doc_bytes.seek(0)
        return doc_bytes.getvalue()
    
    @staticmethod
    def _is_section_header(line: str) -> bool:
        """Determine if a line is likely a section header"""
        headers = [
            'summary', 'objective', 'experience', 'work experience', 'employment',
            'education', 'skills', 'technical skills', 'certifications', 'projects',
            'achievements', 'awards', 'publications', 'languages', 'interests',
            'references', 'contact', 'personal information'
        ]
        
        line_lower = line.lower().strip()
        
        # Check if line matches common headers
        if line_lower in headers:
            return True
        
        # Check if line is all caps (common for headers)
        if line.isupper() and len(line.split()) <= 3:
            return True
        
        # Check if line ends with colon
        if line.endswith(':') and len(line.split()) <= 3:
            return True
        
        return False
    
    @staticmethod
    def create_text_file(cv_text: str, filename: str = "improved_cv.txt") -> bytes:
        """Create a text file from CV text"""
        return cv_text.encode('utf-8')
    
    @staticmethod
    def validate_cv_text(cv_text: str) -> bool:
        """Validate that CV text contains essential elements"""
        cv_lower = cv_text.lower()
        
        # Check for essential sections
        required_elements = ['experience', 'education', 'skills']
        found_elements = sum(1 for element in required_elements if element in cv_lower)
        
        # Check for contact information
        has_contact = any(indicator in cv_lower for indicator in ['email', '@', 'phone'])
        
        return found_elements >= 2 and has_contact and len(cv_text.strip()) >= 200