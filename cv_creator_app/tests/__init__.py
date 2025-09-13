"""
Test package for CV Creator Agent

This package contains unit tests, integration tests, and fixtures
for the CV Creator Agent application.

Test modules:
- test_nodes.py: Tests for individual LangGraph nodes
- test_document_parser.py: Tests for document parsing functionality
- test_cv_generator.py: Tests for CV generation utilities
- test_agent.py: Integration tests for the complete agent workflow
"""

import os
import sys
from pathlib import Path

# Add the parent directory to the Python path so we can import cv_agent
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

# Test configuration
TEST_DATA_DIR = current_dir / "test_data"
SAMPLE_RESUMES_DIR = TEST_DATA_DIR / "resumes"
SAMPLE_JDS_DIR = TEST_DATA_DIR / "job_descriptions"

# Create test data directories if they don't exist
TEST_DATA_DIR.mkdir(exist_ok=True)
SAMPLE_RESUMES_DIR.mkdir(exist_ok=True)
SAMPLE_JDS_DIR.mkdir(exist_ok=True)

# Test environment variables
os.environ.setdefault("FIREWORKS_API_KEY", "test_api_key_for_mocking")
os.environ.setdefault("ENVIRONMENT", "test")

# Common test constants
MOCK_RESUME_CONTENT = """
John Doe
Software Engineer
john.doe@email.com | (555) 123-4567 | San Francisco, CA

EXPERIENCE
Software Engineer | Tech Corp | 2020-2024
• Developed web applications using Python and Django
• Collaborated with cross-functional teams
• Implemented automated testing procedures

EDUCATION
Bachelor of Science in Computer Science | State University | 2020

SKILLS
Programming: Python, JavaScript, SQL
Frameworks: Django, React
Tools: Git, Docker, AWS
"""

MOCK_JOB_DESCRIPTION = """
Senior Software Engineer Position

We are looking for a Senior Software Engineer with:

REQUIREMENTS:
- 5+ years of software development experience
- Expert-level Python and Django skills
- Experience with cloud platforms (AWS, GCP)
- Knowledge of containerization (Docker, Kubernetes)
- Strong problem-solving and communication skills
- Bachelor's degree in Computer Science or related field

RESPONSIBILITIES:
- Design and develop scalable web applications
- Lead technical architecture decisions
- Mentor junior developers
- Collaborate with product and design teams
- Participate in code reviews and technical discussions

PREFERRED QUALIFICATIONS:
- Experience with microservices architecture
- Knowledge of DevOps practices
- Familiarity with machine learning concepts
- Previous leadership experience
"""

# Test utility functions
def create_mock_resume_file(filename: str = "test_resume.txt") -> Path:
    """Create a mock resume file for testing"""
    file_path = SAMPLE_RESUMES_DIR / filename
    with open(file_path, 'w') as f:
        f.write(MOCK_RESUME_CONTENT)
    return file_path

def create_mock_jd_file(filename: str = "test_jd.txt") -> Path:
    """Create a mock job description file for testing"""
    file_path = SAMPLE_JDS_DIR / filename
    with open(file_path, 'w') as f:
        f.write(MOCK_JOB_DESCRIPTION)
    return file_path

def cleanup_test_files():
    """Clean up test files after tests"""
    import shutil
    if TEST_DATA_DIR.exists():
        shutil.rmtree(TEST_DATA_DIR)