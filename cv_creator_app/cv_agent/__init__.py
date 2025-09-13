# cv_agent/__init__.py
"""
AI CV Creator Agent

A LangGraph-based application that analyzes resumes against job descriptions
and generates improved, ATS-compliant CVs.
"""

__version__ = "1.0.0"
__author__ = "AI CV Creator Agent"
__description__ = "Transform your resume to match job descriptions with AI-powered analysis"

# tests/__init__.py
"""Test package for CV Creator Agent"""

# tests/test_nodes.py
import pytest
from unittest.mock import Mock, patch
from cv_agent.nodes import (
    analyze_resume_node,
    analyze_job_description_node,
    match_analysis_node
)
from cv_agent.state import CVCreatorState


class TestNodes:
    
    def test_analyze_resume_node_no_resume(self):
        """Test resume analysis node with no resume"""
        state = CVCreatorState(messages=[])
        result = analyze_resume_node(state)
        assert "error" in result
        assert "No resume uploaded" in result["error"]
    
    @patch('cv_agent.nodes.client_analyzer')
    def test_analyze_resume_node_success(self, mock_client):
        """Test successful resume analysis"""
        # Mock LLM response
        mock_response = Mock()
        mock_response.content = '''{
            "personal_info": {"name": "John Doe", "email": "john@example.com"},
            "summary": "Software Engineer",
            "experience": [],
            "education": [],
            "skills": {"technical": ["Python"], "soft": [], "tools": []},
            "certifications": [],
            "projects": [],
            "total_experience_years": "5",
            "key_keywords": ["Python", "Software"]
        }'''
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            uploaded_resume="John Doe\nSoftware Engineer with 5 years experience..."
        )
        
        result = analyze_resume_node(state)
        
        assert "resume_analysis" in result
        assert result["current_step"] == "resume_analyzed"
        assert result["resume_analysis"]["personal_info"]["name"] == "John Doe"
    
    def test_analyze_job_description_node_no_jd(self):
        """Test JD analysis node with no job description"""
        state = CVCreatorState(messages=[])
        result = analyze_job_description_node(state)
        assert "error" in result
        assert "No job description provided" in result["error"]
    
    @patch('cv_agent.nodes.client_analyzer')
    def test_analyze_job_description_node_success(self, mock_client):
        """Test successful job description analysis"""
        # Mock LLM response
        mock_response = Mock()
        mock_response.content = '''{
            "job_title": "Senior Software Engineer",
            "company": "Tech Corp",
            "required_skills": {"technical": ["Python", "Django"], "soft": [], "tools": []},
            "preferred_skills": {"technical": [], "soft": [], "tools": []},
            "experience_required": {"minimum_years": "5", "preferred_years": "7", "specific_experience": []},
            "education_requirements": {"minimum_degree": "Bachelor", "preferred_degree": "Master", "fields": []},
            "certifications": [],
            "key_responsibilities": [],
            "important_keywords": ["Python", "Django"],
            "company_culture": "Fast-paced startup"
        }'''
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            job_description="Senior Software Engineer position requiring Python and Django..."
        )
        
        result = analyze_job_description_node(state)
        
        assert "jd_analysis" in result
        assert result["current_step"] == "jd_analyzed"
        assert result["jd_analysis"]["job_title"] == "Senior Software Engineer"
    
    def test_match_analysis_node_missing_data(self):
        """Test match analysis with missing resume or JD analysis"""
        state = CVCreatorState(messages=[])
        result = match_analysis_node(state)
        assert "error" in result
        assert "Both resume and job description must be analyzed first" in result["error"]
    
    @patch('cv_agent.nodes.client_analyzer')
    def test_match_analysis_node_success(self, mock_client):
        """Test successful match analysis"""
        # Mock LLM response
        mock_response = Mock()
        mock_response.content = '''{
            "match_percentage": 75.5,
            "skill_match": {"technical_match_percentage": 70.0, "soft_skills_match_percentage": 80.0, "tools_match_percentage": 60.0},
            "experience_match": {"years_match": true, "experience_type_match_percentage": 85.0, "gap_in_years": ""},
            "education_match": {"meets_minimum": true, "education_match_percentage": 100.0},
            "keyword_match": {"matched_keywords": ["Python"], "missing_keywords": ["Django"], "keyword_match_percentage": 50.0},
            "gaps_identified": ["Missing Django experience", "Need more backend frameworks"],
            "strengths": ["Strong Python background"],
            "recommendations": ["Highlight any Django projects"]
        }'''
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            resume_analysis={"personal_info": {"name": "John Doe"}},
            jd_analysis={"job_title": "Senior Software Engineer"}
        )
        
        result = match_analysis_node(state)
        
        assert "match_analysis" in result
        assert result["current_step"] == "match_analyzed"
        assert result["match_percentage"] == 75.5
        assert "Missing Django experience" in result["identified_gaps"]


if __name__ == "__main__":
    pytest.main([__file__])