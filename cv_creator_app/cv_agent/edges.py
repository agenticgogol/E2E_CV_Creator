from cv_agent.state import CVCreatorState


def should_continue(state: CVCreatorState) -> str:
    """Main routing logic - simplified and more direct"""
    
    # Check for errors first
    if state.get("error"):
        return "END"
    
    current_step = state.get("current_step", "")
    
    # Direct routing based on what's been completed
    if current_step == "upload":
        if state.get("uploaded_resume") and state.get("job_description"):
            return "analyze_resume"
        else:
            return "END"  # Missing required inputs
    
    elif current_step == "resume_analyzed":
        return "analyze_jd"
    
    elif current_step == "jd_analyzed":
        return "match_analysis"
    
    elif current_step == "match_analyzed":
        return "generate_cv"
    
    elif current_step == "cv_generated":
        return "apply_feedback"
    
    elif current_step == "cv_finalized":
        return "final_analysis"
    
    elif current_step == "analysis_complete":
        return "END"
    
    else:
        # Default case - end the graph
        return "END"


# Simplified edge functions for specific transitions
def after_resume_analysis(state: CVCreatorState) -> str:
    """Route after resume analysis"""
    if state.get("error"):
        return "END"
    return "analyze_jd"


def after_jd_analysis(state: CVCreatorState) -> str:
    """Route after job description analysis"""
    if state.get("error"):
        return "END"
    return "match_analysis"


def after_match_analysis(state: CVCreatorState) -> str:
    """Route after match analysis"""
    if state.get("error"):
        return "END"
    return "generate_cv"


def after_cv_generation(state: CVCreatorState) -> str:
    """Route after CV generation"""
    if state.get("error"):
        return "END"
    return "apply_feedback"


def after_feedback_application(state: CVCreatorState) -> str:
    """Route after applying feedback"""
    if state.get("error"):
        return "END"
    return "final_analysis"


def after_final_analysis(state: CVCreatorState) -> str:
    """Route after final analysis"""
    return "END"  # Always end after final analysis