import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from cv_agent.nodes import (
    analyze_resume_node,
    analyze_job_description_node,
    match_analysis_node,
    generate_improved_cv_node,
    apply_user_feedback_node,
    final_analysis_node
)
from cv_agent.state import CVCreatorState


class TestAnalyzeResumeNode:
    
    def test_no_resume_uploaded(self):
        """Test resume analysis node with no resume"""
        state = CVCreatorState(messages=[])
        result = analyze_resume_node(state)
        assert "error" in result
        assert "No resume uploaded" in result["error"]
    
    @patch('cv_agent.nodes.client_analyzer')
    def test_successful_resume_analysis(self, mock_client):
        """Test successful resume analysis"""
        # Mock LLM response
        mock_response = Mock()
        mock_response.content = json.dumps({
            "personal_info": {
                "name": "John Doe",
                "email": "john.doe@email.com",
                "phone": "+1-555-0123",
                "location": "San Francisco, CA"
            },
            "summary": "Experienced Software Engineer with 5+ years in web development",
            "experience": [
                {
                    "company": "Tech Corp",
                    "position": "Software Engineer",
                    "duration": "2019-2024",
                    "responsibilities": ["Developed web applications", "Led team of 3 developers"]
                }
            ],
            "education": [
                {
                    "institution": "Stanford University",
                    "degree": "BS Computer Science",
                    "year": "2019"
                }
            ],
            "skills": {
                "technical": ["Python", "JavaScript", "React"],
                "soft": ["Leadership", "Communication"],
                "tools": ["Git", "Docker", "AWS"]
            },
            "certifications": ["AWS Certified Developer"],
            "projects": [
                {
                    "name": "E-commerce Platform",
                    "description": "Built scalable e-commerce solution",
                    "technologies": ["Python", "Django", "PostgreSQL"]
                }
            ],
            "total_experience_years": "5",
            "key_keywords": ["Python", "JavaScript", "Software Engineer"]
        })
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            uploaded_resume="John Doe\nSoftware Engineer\njohn.doe@email.com\n+1-555-0123\n\nExperience:\nTech Corp - Software Engineer (2019-2024)"
        )
        
        result = analyze_resume_node(state)
        
        assert "resume_analysis" in result
        assert result["current_step"] == "resume_analyzed"
        assert result["resume_analysis"]["personal_info"]["name"] == "John Doe"
        assert "Python" in result["resume_analysis"]["skills"]["technical"]
    
    @patch('cv_agent.nodes.client_analyzer')
    def test_json_parsing_error(self, mock_client):
        """Test handling of invalid JSON response"""
        mock_response = Mock()
        mock_response.content = "Invalid JSON response"
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            uploaded_resume="Sample resume content"
        )
        
        result = analyze_resume_node(state)
        assert "error" in result
        assert "Error analyzing resume" in result["error"]


class TestAnalyzeJobDescriptionNode:
    
    def test_no_job_description(self):
        """Test JD analysis node with no job description"""
        state = CVCreatorState(messages=[])
        result = analyze_job_description_node(state)
        assert "error" in result
        assert "No job description provided" in result["error"]
    
    @patch('cv_agent.nodes.client_analyzer')
    def test_successful_jd_analysis(self, mock_client):
        """Test successful job description analysis"""
        mock_response = Mock()
        mock_response.content = json.dumps({
            "job_title": "Senior Software Engineer",
            "company": "Innovation Labs",
            "required_skills": {
                "technical": ["Python", "Django", "REST APIs"],
                "soft": ["Problem solving", "Team collaboration"],
                "tools": ["Git", "Docker", "Kubernetes"]
            },
            "preferred_skills": {
                "technical": ["React", "TypeScript"],
                "soft": ["Leadership"],
                "tools": ["AWS", "Jenkins"]
            },
            "experience_required": {
                "minimum_years": "5",
                "preferred_years": "7",
                "specific_experience": ["Web application development", "API design"]
            },
            "education_requirements": {
                "minimum_degree": "Bachelor's",
                "preferred_degree": "Master's",
                "fields": ["Computer Science", "Engineering"]
            },
            "certifications": ["AWS Certified Solutions Architect"],
            "key_responsibilities": [
                "Design and implement scalable web applications",
                "Lead technical decisions for the team",
                "Mentor junior developers"
            ],
            "important_keywords": ["Python", "Django", "REST", "scalable", "senior"],
            "company_culture": "Fast-paced startup environment with focus on innovation"
        })
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            job_description="Senior Software Engineer position at Innovation Labs. We're looking for 5+ years experience with Python, Django, and REST APIs..."
        )
        
        result = analyze_job_description_node(state)
        
        assert "jd_analysis" in result
        assert result["current_step"] == "jd_analyzed"
        assert result["jd_analysis"]["job_title"] == "Senior Software Engineer"
        assert "Python" in result["jd_analysis"]["required_skills"]["technical"]


class TestMatchAnalysisNode:
    
    def test_missing_analysis_data(self):
        """Test match analysis with missing resume or JD analysis"""
        # Test with no resume analysis
        state = CVCreatorState(
            messages=[],
            jd_analysis={"job_title": "Engineer"}
        )
        result = match_analysis_node(state)
        assert "error" in result
        
        # Test with no JD analysis
        state = CVCreatorState(
            messages=[],
            resume_analysis={"personal_info": {"name": "John"}}
        )
        result = match_analysis_node(state)
        assert "error" in result
    
    @patch('cv_agent.nodes.client_analyzer')
    def test_successful_match_analysis(self, mock_client):
        """Test successful match analysis"""
        mock_response = Mock()
        mock_response.content = json.dumps({
            "match_percentage": 78.5,
            "skill_match": {
                "technical_match_percentage": 75.0,
                "soft_skills_match_percentage": 85.0,
                "tools_match_percentage": 70.0
            },
            "experience_match": {
                "years_match": True,
                "experience_type_match_percentage": 80.0,
                "gap_in_years": ""
            },
            "education_match": {
                "meets_minimum": True,
                "education_match_percentage": 100.0
            },
            "keyword_match": {
                "matched_keywords": ["Python", "JavaScript", "Git"],
                "missing_keywords": ["Django", "Kubernetes"],
                "keyword_match_percentage": 60.0
            },
            "gaps_identified": [
                "Missing Django framework experience",
                "No Kubernetes experience mentioned",
                "Could emphasize REST API design experience"
            ],
            "strengths": [
                "Strong Python programming background",
                "Good JavaScript and React skills",
                "Relevant project experience"
            ],
            "recommendations": [
                "Highlight any Django projects or coursework",
                "Mention containerization experience if any",
                "Emphasize API development work"
            ]
        })
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            resume_analysis={
                "personal_info": {"name": "John Doe"},
                "skills": {"technical": ["Python", "JavaScript"]}
            },
            jd_analysis={
                "job_title": "Senior Software Engineer",
                "required_skills": {"technical": ["Python", "Django"]}
            }
        )
        
        result = match_analysis_node(state)
        
        assert "match_analysis" in result
        assert result["current_step"] == "match_analyzed"
        assert result["match_percentage"] == 78.5
        assert len(result["identified_gaps"]) == 3
        assert "Missing Django framework experience" in result["identified_gaps"]


class TestGenerateImprovedCVNode:
    
    def test_missing_prerequisites(self):
        """Test CV generation with missing analysis data"""
        state = CVCreatorState(messages=[])
        result = generate_improved_cv_node(state)
        assert "error" in result
        assert "Complete analysis required" in result["error"]
    
    @patch('cv_agent.nodes.client_generator')
    def test_successful_cv_generation(self, mock_client):
        """Test successful CV generation"""
        mock_response = Mock()
        mock_response.content = """John Doe
john.doe@email.com | +1-555-0123 | San Francisco, CA

PROFESSIONAL SUMMARY
Experienced Software Engineer with 5+ years specializing in Python development and web applications. Proven track record in Django framework development and REST API design.

TECHNICAL SKILLS
• Programming Languages: Python, JavaScript, TypeScript
• Frameworks: Django, React, REST APIs
• Tools: Git, Docker, Kubernetes, AWS
• Databases: PostgreSQL, MySQL

PROFESSIONAL EXPERIENCE
Senior Software Engineer | Tech Corp | 2019-2024
• Developed scalable web applications using Django and REST APIs
• Led team of 3 developers in full-stack development projects
• Implemented containerized deployments using Docker and Kubernetes
• Designed and maintained REST APIs serving 10,000+ daily users

EDUCATION
Bachelor of Science in Computer Science | Stanford University | 2019

PROJECTS
E-commerce Platform
• Built scalable e-commerce solution using Python, Django, and PostgreSQL
• Implemented REST API architecture for seamless frontend integration"""
        
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            uploaded_resume="Original resume content...",
            resume_analysis={"personal_info": {"name": "John Doe"}},
            jd_analysis={"job_title": "Senior Software Engineer"},
            match_analysis={"gaps_identified": ["Missing Django experience"]}
        )
        
        result = generate_improved_cv_node(state)
        
        assert "improved_cv" in result
        assert result["current_step"] == "cv_generated"
        assert "Django" in result["improved_cv"]
        assert "John Doe" in result["improved_cv"]


class TestApplyUserFeedbackNode:
    
    def test_no_improved_cv(self):
        """Test feedback application with no CV to modify"""
        state = CVCreatorState(messages=[])
        result = apply_user_feedback_node(state)
        assert "error" in result
        assert "No improved CV to modify" in result["error"]
    
    def test_no_feedback_provided(self):
        """Test using improved CV as final when no feedback provided"""
        state = CVCreatorState(
            messages=[],
            improved_cv="Sample improved CV content"
        )
        
        result = apply_user_feedback_node(state)
        
        assert "final_cv" in result
        assert result["final_cv"] == "Sample improved CV content"
        assert result["current_step"] == "cv_finalized"
    
    @patch('cv_agent.nodes.client_generator')
    def test_successful_feedback_application(self, mock_client):
        """Test successful application of user feedback"""
        mock_response = Mock()
        mock_response.content = "Updated CV with user feedback applied..."
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            improved_cv="Original improved CV...",
            user_feedback="Please add more emphasis on leadership skills",
            jd_analysis={"job_title": "Senior Engineer"}
        )
        
        result = apply_user_feedback_node(state)
        
        assert "final_cv" in result
        assert result["current_step"] == "cv_finalized"
        assert result["final_cv"] == "Updated CV with user feedback applied..."


class TestFinalAnalysisNode:
    
    def test_missing_final_cv(self):
        """Test final analysis with missing final CV"""
        state = CVCreatorState(messages=[])
        result = final_analysis_node(state)
        assert "error" in result
        assert "Final CV and job analysis required" in result["error"]
    
    @patch('cv_agent.nodes.client_analyzer')
    def test_successful_final_analysis(self, mock_client):
        """Test successful final analysis"""
        mock_response = Mock()
        mock_response.content = json.dumps({
            "new_match_percentage": 92.5,
            "improvement": {
                "percentage_increase": 14.0,
                "gaps_addressed": [
                    "Added Django framework experience",
                    "Highlighted REST API development",
                    "Included Kubernetes experience"
                ],
                "remaining_gaps": [
                    "Could add more leadership examples"
                ],
                "new_strengths": [
                    "Enhanced technical skills section",
                    "Better keyword optimization"
                ]
            },
            "ats_compliance": {
                "score": 95.0,
                "compliant_areas": [
                    "Standard section headers",
                    "Clean formatting",
                    "Proper keyword density"
                ],
                "recommendations": [
                    "Consider adding skills summary"
                ]
            },
            "summary": "Significantly improved CV with 14% increase in match score. Successfully addressed key gaps while maintaining ATS compliance."
        })
        mock_client.invoke.return_value = mock_response
        
        state = CVCreatorState(
            messages=[],
            final_cv="Final CV content...",
            jd_analysis={"job_title": "Senior Engineer"},
            identified_gaps=["Missing Django", "No Kubernetes experience"]
        )
        
        result = final_analysis_node(state)
        
        assert result["match_percentage"] == 92.5
        assert result["current_step"] == "analysis_complete"
        assert len(result["addressed_gaps"]) == 3
        assert len(result["remaining_gaps"]) == 1
        assert "final_analysis" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])