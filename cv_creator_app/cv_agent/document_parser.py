import mammoth
import PyPDF2
from docx import Document
import io
from typing import Optional


class DocumentParser:
    
    @staticmethod
    def extract_text_from_pdf(file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise ValueError(f"Error parsing PDF: {str(e)}")
    
    @staticmethod
    def extract_text_from_docx(file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            doc_file = io.BytesIO(file_content)
            doc = Document(doc_file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise ValueError(f"Error parsing DOCX: {str(e)}")
    
    @staticmethod
    def extract_text_from_doc(file_content: bytes) -> str:
        """Extract text from DOC file using mammoth"""
        try:
            doc_file = io.BytesIO(file_content)
            result = mammoth.extract_raw_text(doc_file)
            return result.value.strip()
        except Exception as e:
            raise ValueError(f"Error parsing DOC: {str(e)}")
    
    @classmethod
    def parse_document(cls, file_content, filename: str) -> str:
        """Parse document based on file extension"""
        # Handle different types of file_content
        if hasattr(file_content, 'read'):
            # It's a file-like object (SpooledTemporaryFile)
            file_content.seek(0)  # Reset file pointer
            file_bytes = file_content.read()
        elif isinstance(file_content, bytes):
            # It's already bytes
            file_bytes = file_content
        else:
            # Try to convert to bytes
            try:
                file_bytes = bytes(file_content)
            except Exception:
                raise ValueError(f"Unsupported file content type: {type(file_content)}")
        
        filename_lower = filename.lower()
        
        if filename_lower.endswith('.pdf'):
            return cls.extract_text_from_pdf(file_bytes)
        elif filename_lower.endswith('.docx'):
            return cls.extract_text_from_docx(file_bytes)
        elif filename_lower.endswith('.doc'):
            return cls.extract_text_from_doc(file_bytes)
        elif filename_lower.endswith('.txt'):
            return file_bytes.decode('utf-8')
        else:
            raise ValueError(f"Unsupported file format: {filename}")
    
    @staticmethod
    def validate_resume(text: str) -> bool:
        """Basic validation to check if text looks like a resume"""
        resume_keywords = [
            'experience', 'education', 'skills', 'work', 'employment',
            'university', 'college', 'degree', 'contact', 'email',
            'phone', 'address', 'objective', 'summary', 'projects'
        ]
        
        text_lower = text.lower()
        found_keywords = sum(1 for keyword in resume_keywords if keyword in text_lower)
        
        # Require at least 3 resume-related keywords and minimum length
        return found_keywords >= 3 and len(text.strip()) >= 100
    
    @staticmethod
    def validate_job_description(text: str) -> bool:
        """Basic validation to check if text looks like a job description"""
        jd_keywords = [
            'requirements', 'responsibilities', 'qualifications', 'experience',
            'skills', 'required', 'preferred', 'must have', 'should have',
            'position', 'role', 'job', 'company', 'team', 'work', 'years'
        ]
        
        text_lower = text.lower()
        found_keywords = sum(1 for keyword in jd_keywords if keyword in text_lower)
        
        # Require at least 3 JD-related keywords and minimum length
        return found_keywords >= 3 and len(text.strip()) >= 50