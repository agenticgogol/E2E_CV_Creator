from typing import Annotated, Optional, Dict, List, Any
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage

# For newer versions of LangGraph, we may need to import add_messages differently
try:
    from langgraph.graph.message import add_messages
except ImportError:
    from langgraph.graph import add_messages


class CVCreatorState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    
    # Document uploads
    uploaded_resume: Optional[str]  # Resume content as text
    job_description: Optional[str]  # JD content as text
    
    # Analysis results
    resume_analysis: Optional[Dict[str, Any]]  # Structured resume data
    jd_analysis: Optional[Dict[str, Any]]  # Structured JD requirements
    match_analysis: Optional[Dict[str, Any]]  # Match score and gaps
    
    # CV Generation
    improved_cv: Optional[str]  # Generated improved CV content
    final_cv: Optional[str]  # Final CV after user feedback
    user_feedback: Optional[str]  # User modifications/feedback
    
    # Processing state
    current_step: str  # Track which step we're on
    processing: bool  # UI loading state
    error: Optional[str]  # Error messages
    
    # Results for UI
    match_percentage: Optional[float]
    identified_gaps: Optional[List[str]]
    addressed_gaps: Optional[List[str]]
    remaining_gaps: Optional[List[str]]