import json
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage
from cv_agent.clients import client_analyzer, client_generator
from cv_agent.state import CVCreatorState


def analyze_resume_node(state: CVCreatorState) -> Dict[str, Any]:
    """Extract structured information from resume"""
    
    if not state.get("uploaded_resume"):
        return {"error": "No resume uploaded"}
    
    prompt = f"""
    Analyze the following resume and extract structured information in JSON format:
    
    Resume Content:
    {state["uploaded_resume"]}
    
    Extract the following information in this exact JSON structure:
    {{
        "personal_info": {{
            "name": "Full name",
            "email": "email address",
            "phone": "phone number",
            "location": "city, country"
        }},
        "summary": "Professional summary or objective",
        "experience": [
            {{
                "company": "Company name",
                "position": "Job title",
                "duration": "Time period",
                "responsibilities": ["List of responsibilities/achievements"]
            }}
        ],
        "education": [
            {{
                "institution": "School/University name",
                "degree": "Degree type and field",
                "year": "Graduation year"
            }}
        ],
        "skills": {{
            "technical": ["List of technical skills"],
            "soft": ["List of soft skills"],
            "tools": ["List of tools/software"]
        }},
        "certifications": ["List of certifications"],
        "projects": [
            {{
                "name": "Project name",
                "description": "Brief description",
                "technologies": ["Technologies used"]
            }}
        ],
        "total_experience_years": "Number of years of total experience",
        "key_keywords": ["Important keywords from the resume"]
    }}
    
    Only return valid JSON, no additional text.
    """
    
    try:
        response = client_analyzer.invoke([
            SystemMessage(content="You are an expert resume parser. Return only valid JSON."),
            HumanMessage(content=prompt)
        ])
        
        # Clean the response and parse JSON
        content = response.content.strip()
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
        
        resume_analysis = json.loads(content)
        
        return {
            "resume_analysis": resume_analysis,
            "current_step": "resume_analyzed"
        }
        
    except Exception as e:
        return {"error": f"Error analyzing resume: {str(e)}"}


def analyze_job_description_node(state: CVCreatorState) -> Dict[str, Any]:
    """Extract requirements from job description"""
    
    if not state.get("job_description"):
        return {"error": "No job description provided"}
    
    prompt = f"""
    Analyze the following job description and extract requirements in JSON format:
    
    Job Description:
    {state["job_description"]}
    
    Extract the following information in this exact JSON structure:
    {{
        "job_title": "Position title",
        "company": "Company name (if mentioned)",
        "required_skills": {{
            "technical": ["List of required technical skills"],
            "soft": ["List of required soft skills"],
            "tools": ["List of required tools/software"]
        }},
        "preferred_skills": {{
            "technical": ["List of preferred technical skills"],
            "soft": ["List of preferred soft skills"],
            "tools": ["List of preferred tools/software"]
        }},
        "experience_required": {{
            "minimum_years": "Minimum years required",
            "preferred_years": "Preferred years",
            "specific_experience": ["Specific types of experience needed"]
        }},
        "education_requirements": {{
            "minimum_degree": "Minimum degree required",
            "preferred_degree": "Preferred degree",
            "fields": ["Relevant fields of study"]
        }},
        "certifications": ["Required or preferred certifications"],
        "key_responsibilities": ["Main job responsibilities"],
        "important_keywords": ["Critical keywords that should appear in resume"],
        "company_culture": "Brief description of company culture/values"
    }}
    
    Only return valid JSON, no additional text.
    """
    
    try:
        response = client_analyzer.invoke([
            SystemMessage(content="You are an expert job description analyzer. Return only valid JSON."),
            HumanMessage(content=prompt)
        ])
        
        # Clean the response and parse JSON
        content = response.content.strip()
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
        
        jd_analysis = json.loads(content)
        
        return {
            "jd_analysis": jd_analysis,
            "current_step": "jd_analyzed"
        }
        
    except Exception as e:
        return {"error": f"Error analyzing job description: {str(e)}"}


def match_analysis_node(state: CVCreatorState) -> Dict[str, Any]:
    """Analyze match between resume and job description"""
    
    if not state.get("resume_analysis") or not state.get("jd_analysis"):
        return {"error": "Both resume and job description must be analyzed first"}
    
    prompt = f"""
    Compare the resume analysis with job requirements and provide a detailed match analysis:
    
    RESUME ANALYSIS:
    {json.dumps(state["resume_analysis"], indent=2)}
    
    JOB REQUIREMENTS:
    {json.dumps(state["jd_analysis"], indent=2)}
    
    Provide analysis in this exact JSON structure:
    {{
        "match_percentage": 85.5,
        "skill_match": {{
            "technical_match_percentage": 75.0,
            "soft_skills_match_percentage": 90.0,
            "tools_match_percentage": 60.0
        }},
        "experience_match": {{
            "years_match": true/false,
            "experience_type_match_percentage": 80.0,
            "gap_in_years": "Description if there's a gap"
        }},
        "education_match": {{
            "meets_minimum": true/false,
            "education_match_percentage": 100.0
        }},
        "keyword_match": {{
            "matched_keywords": ["list", "of", "matched", "keywords"],
            "missing_keywords": ["list", "of", "missing", "keywords"],
            "keyword_match_percentage": 70.0
        }},
        "gaps_identified": [
            "Specific gap 1 (e.g., Missing Python programming skill)",
            "Specific gap 2 (e.g., Needs 2 more years of ML experience)",
            "Specific gap 3 (e.g., Missing AWS certification)"
        ],
        "strengths": [
            "Strength 1 (e.g., Strong Java programming background)",
            "Strength 2 (e.g., Excellent leadership experience)"
        ],
        "recommendations": [
            "Recommendation 1 (e.g., Highlight Python projects if any)",
            "Recommendation 2 (e.g., Emphasize ML-related work)"
        ]
    }}
    
    Calculate the overall match percentage based on:
    - Skills match (40% weight)
    - Experience match (30% weight)
    - Keyword match (20% weight)
    - Education match (10% weight)
    
    Only return valid JSON, no additional text.
    """
    
    try:
        response = client_analyzer.invoke([
            SystemMessage(content="You are an expert at matching resumes to job requirements. Return only valid JSON."),
            HumanMessage(content=prompt)
        ])
        
        # Clean the response and parse JSON
        content = response.content.strip()
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
        
        match_analysis = json.loads(content)
        
        return {
            "match_analysis": match_analysis,
            "match_percentage": match_analysis.get("match_percentage", 0),
            "identified_gaps": match_analysis.get("gaps_identified", []),
            "current_step": "match_analyzed"
        }
        
    except Exception as e:
        return {"error": f"Error in match analysis: {str(e)}"}


def generate_improved_cv_node(state: CVCreatorState) -> Dict[str, Any]:
    """Generate an improved CV based on gap analysis"""
    
    if not all([state.get("resume_analysis"), state.get("jd_analysis"), state.get("match_analysis")]):
        return {"error": "Complete analysis required before CV generation"}
    
    prompt = f"""
    Create an improved, ATS-compliant resume based on the original resume and identified gaps.
    
    ORIGINAL RESUME ANALYSIS:
    {json.dumps(state["resume_analysis"], indent=2)}
    
    JOB REQUIREMENTS:
    {json.dumps(state["jd_analysis"], indent=2)}
    
    MATCH ANALYSIS & GAPS:
    {json.dumps(state["match_analysis"], indent=2)}
    
    ORIGINAL RESUME TEXT:
    {state["uploaded_resume"]}
    
    Create an improved resume that:
    1. Maintains all truthful information from the original
    2. Incorporates missing keywords naturally
    3. Restructures bullet points for better impact
    4. Follows ATS-compliant formatting
    5. Addresses identified gaps where possible
    6. Uses action verbs and quantified achievements
    
    Requirements for ATS compliance:
    - Use standard section headers (Summary, Experience, Education, Skills, etc.)
    - Simple formatting, no tables or images
    - Use bullet points for experience
    - Include relevant keywords naturally
    - Clear contact information at top
    
    Return the complete improved resume in plain text format. Do not include any JSON or markdown formatting.
    Start directly with the contact information.
    """
    
    try:
        response = client_generator.invoke([
            SystemMessage(content="You are an expert resume writer specializing in ATS-compliant resumes. Create compelling, truthful resumes that highlight candidate strengths while addressing job requirements."),
            HumanMessage(content=prompt)
        ])
        
        improved_cv = response.content.strip()
        
        return {
            "improved_cv": improved_cv,
            "current_step": "cv_generated"
        }
        
    except Exception as e:
        return {"error": f"Error generating improved CV: {str(e)}"}


def apply_user_feedback_node(state: CVCreatorState) -> Dict[str, Any]:
    """Apply user feedback to the generated CV"""
    
    if not state.get("improved_cv"):
        return {"error": "No improved CV to modify"}
    
    if not state.get("user_feedback"):
        # No feedback provided, use improved CV as final
        return {
            "final_cv": state["improved_cv"],
            "current_step": "cv_finalized"
        }
    
    prompt = f"""
    Apply the user's feedback to improve the CV further:
    
    CURRENT CV:
    {state["improved_cv"]}
    
    USER FEEDBACK:
    {state["user_feedback"]}
    
    JOB REQUIREMENTS (for context):
    {json.dumps(state.get("jd_analysis", {}), indent=2)}
    
    Apply the user's feedback while:
    1. Maintaining ATS compliance
    2. Keeping all information truthful
    3. Ensuring the changes align with job requirements
    4. Maintaining professional formatting
    
    Return the updated resume in plain text format.
    """
    
    try:
        response = client_generator.invoke([
            SystemMessage(content="You are an expert resume editor. Apply user feedback thoughtfully while maintaining resume quality and ATS compliance."),
            HumanMessage(content=prompt)
        ])
        
        final_cv = response.content.strip()
        
        return {
            "final_cv": final_cv,
            "current_step": "cv_finalized"
        }
        
    except Exception as e:
        return {"error": f"Error applying user feedback: {str(e)}"}


def final_analysis_node(state: CVCreatorState) -> Dict[str, Any]:
    """Perform final analysis of the improved CV"""
    
    if not state.get("final_cv") or not state.get("jd_analysis"):
        return {"error": "Final CV and job analysis required"}
    
    prompt = f"""
    Analyze the final CV against the job requirements and provide updated match analysis:
    
    FINAL CV:
    {state["final_cv"]}
    
    JOB REQUIREMENTS:
    {json.dumps(state["jd_analysis"], indent=2)}
    
    ORIGINAL GAPS IDENTIFIED:
    {state.get("identified_gaps", [])}
    
    Provide analysis in this JSON structure:
    {{
        "new_match_percentage": 92.5,
        "improvement": {{
            "percentage_increase": 7.5,
            "gaps_addressed": ["List of gaps that were addressed"],
            "remaining_gaps": ["List of remaining gaps"],
            "new_strengths": ["New strengths highlighted in updated CV"]
        }},
        "ats_compliance": {{
            "score": 95.0,
            "compliant_areas": ["List of ATS compliant aspects"],
            "recommendations": ["Any remaining ATS recommendations"]
        }},
        "summary": "Brief summary of improvements made"
    }}
    
    Only return valid JSON, no additional text.
    """
    
    try:
        response = client_analyzer.invoke([
            SystemMessage(content="You are an expert at analyzing resume improvements. Return only valid JSON."),
            HumanMessage(content=prompt)
        ])
        
        # Clean the response and parse JSON
        content = response.content.strip()
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
        
        final_analysis = json.loads(content)
        
        return {
            "match_percentage": final_analysis.get("new_match_percentage", state.get("match_percentage", 0)),
            "addressed_gaps": final_analysis.get("improvement", {}).get("gaps_addressed", []),
            "remaining_gaps": final_analysis.get("improvement", {}).get("remaining_gaps", []),
            "current_step": "analysis_complete",
            "final_analysis": final_analysis
        }
        
    except Exception as e:
        return {"error": f"Error in final analysis: {str(e)}"}