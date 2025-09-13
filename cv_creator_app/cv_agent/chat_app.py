import os
import asyncio
from typing import Optional, Dict, Any
from fastapi import FastAPI, Request, UploadFile, File
from langchain_core.messages import HumanMessage
# Remove the problematic import - we don't need CompiledGraph type hint
from nicegui import run, ui, app
import json

from cv_agent.state import CVCreatorState
from cv_agent.document_parser import DocumentParser
from cv_agent.cv_generator import CVGenerator
import logging

# Set up logging
logger = logging.getLogger(__name__)

# Global reference to store agent when initialized
_GLOBAL_AGENT = None

def set_global_agent(agent):
    """Set the global agent reference"""
    global _GLOBAL_AGENT
    logger.info(f"set_global_agent called with: {type(agent)}")
    logger.info(f"Setting global agent ID: {id(agent)}")
    _GLOBAL_AGENT = agent
    logger.info(f"Global agent set successfully. Stored: {type(_GLOBAL_AGENT)}")

def get_global_agent():
    """Get the global agent reference"""
    logger.info(f"get_global_agent called. Current agent: {type(_GLOBAL_AGENT) if _GLOBAL_AGENT else 'None'}")
    logger.info(f"Current agent ID: {id(_GLOBAL_AGENT) if _GLOBAL_AGENT else 'None'}")
    return _GLOBAL_AGENT

class CVCreatorPageData:
    def __init__(self):
        self.uploaded_resume: Optional[str] = None
        self.job_description: Optional[str] = None
        self.current_step: str = "upload"
        self.processing: bool = False
        self.error: Optional[str] = None
        
        # Analysis results
        self.match_percentage: Optional[float] = None
        self.identified_gaps: list = []
        self.addressed_gaps: list = []
        self.remaining_gaps: list = []
        
        # CV content
        self.improved_cv: Optional[str] = None
        self.final_cv: Optional[str] = None
        self.user_feedback: Optional[str] = None
        
        # UI state
        self.resume_filename: Optional[str] = None
        self.show_cv_editor: bool = False
        self.show_results: bool = False


class Refreshables:
    @ui.refreshable
    def upload_section(self, page_data: CVCreatorPageData) -> None:
        """File upload section"""
        with ui.card().classes('w-full max-w-4xl mx-auto mb-4'):
            ui.label('Step 1: Upload Your Documents').classes('text-xl font-bold mb-4')
            
            with ui.row().classes('w-full gap-4'):
                # Resume upload
                with ui.column().classes('flex-1'):
                    ui.label('Upload Resume (PDF/DOCX/TXT)').classes('font-semibold')
                    
                    async def handle_resume_upload(e):
                        if e.content:
                            try:
                                page_data.processing = True
                                self.upload_section.refresh(page_data)
                                
                                text = DocumentParser.parse_document(e.content, e.name)
                                if DocumentParser.validate_resume(text):
                                    page_data.uploaded_resume = text
                                    page_data.resume_filename = e.name
                                    page_data.error = None
                                    ui.notify(f'Resume uploaded: {e.name}', type='positive')
                                else:
                                    page_data.error = "File doesn't appear to be a valid resume"
                                    ui.notify('Invalid resume format', type='negative')
                            except Exception as ex:
                                page_data.error = str(ex)
                                ui.notify(f'Upload error: {str(ex)}', type='negative')
                            finally:
                                page_data.processing = False
                                self.upload_section.refresh(page_data)
                    
                    ui.upload(
                        on_upload=handle_resume_upload,
                        multiple=False,
                        max_file_size=10_000_000
                    ).props('accept=".pdf,.docx,.doc,.txt" outlined').classes('w-full')
                    
                    if page_data.resume_filename:
                        ui.label(f'✅ {page_data.resume_filename}').classes('text-green-600 mt-2')
                
                # Job description input
                with ui.column().classes('flex-1'):
                    ui.label('Job Description').classes('font-semibold')
                    
                    def handle_jd_change():
                        if page_data.job_description and DocumentParser.validate_job_description(page_data.job_description):
                            ui.notify('Job description validated', type='positive')
                        elif page_data.job_description:
                            ui.notify('Please enter a complete job description', type='warning')
                    
                    ui.textarea(
                        placeholder='Paste the complete job description here...',
                        value=page_data.job_description or ''
                    ).bind_value(page_data, 'job_description').props(
                        'outlined rows=8'
                    ).classes('w-full').on('blur', handle_jd_change)
            
            # Analysis button
            with ui.row().classes('w-full justify-center mt-4'):
                analyze_button = ui.button(
                    'Analyze Resume Match',
                    on_click=lambda: self.start_analysis(page_data)
                ).props('color=primary size=lg')
                
                # Simple binding - update button state when data changes
                def update_button_state():
                    has_resume = bool(page_data.uploaded_resume)
                    has_jd = bool(page_data.job_description and len(page_data.job_description.strip()) > 10)
                    not_processing = not page_data.processing
                    
                    analyze_button.enabled = has_resume and has_jd and not_processing
                    
                    # Debug info
                    print(f"Button state - Resume: {has_resume}, JD: {has_jd}, Not processing: {not_processing}")
                
                # Call update function initially and when data changes
                update_button_state()
                
                # Update button state when data changes
                ui.timer(0.5, update_button_state)
            
            if page_data.processing:
                with ui.row().classes('w-full justify-center mt-4'):
                    ui.spinner(size='lg')
                    ui.label('Processing...').classes('ml-2')
    
    @ui.refreshable  
    def analysis_results(self, page_data: CVCreatorPageData) -> None:
        """Show analysis results"""
        if not page_data.show_results:
            return
            
        with ui.card().classes('w-full max-w-4xl mx-auto mb-4'):
            ui.label('Step 2: Analysis Results').classes('text-xl font-bold mb-4')
            
            # Match percentage
            if page_data.match_percentage is not None:
                with ui.row().classes('w-full items-center mb-4'):
                    ui.label('Match Score:').classes('font-semibold text-lg')
                    
                    color = 'green' if page_data.match_percentage >= 70 else 'orange' if page_data.match_percentage >= 50 else 'red'
                    ui.label(f'{page_data.match_percentage:.1f}%').classes(f'text-2xl font-bold text-{color}-600 ml-2')
                    
                    ui.linear_progress(
                        value=page_data.match_percentage / 100,
                        color=color
                    ).classes('flex-1 ml-4')
            
            # Gaps identified
            if page_data.identified_gaps:
                with ui.column().classes('w-full mb-4'):
                    ui.label('Gaps Identified:').classes('font-semibold text-lg mb-2')
                    for gap in page_data.identified_gaps:
                        with ui.row().classes('items-center'):
                            ui.icon('warning', color='orange')
                            ui.label(gap).classes('ml-2')
            
            # Generate improved CV button
            with ui.row().classes('w-full justify-center mt-4'):
                ui.button(
                    'Generate Improved CV',
                    on_click=lambda: self.generate_cv(page_data)
                ).props('color=primary size=lg').bind_enabled_from(
                    page_data, 'processing', backward=lambda x: not x
                )
    
    @ui.refreshable
    def cv_editor(self, page_data: CVCreatorPageData) -> None:
        """CV editor and feedback section"""
        if not page_data.show_cv_editor or not page_data.improved_cv:
            return
            
        with ui.card().classes('w-full max-w-4xl mx-auto mb-4'):
            ui.label('Step 3: Review & Edit CV').classes('text-xl font-bold mb-4')
            
            # CV preview/editor
            with ui.column().classes('w-full'):
                ui.label('Generated CV:').classes('font-semibold mb-2')
                
                cv_editor = ui.textarea(
                    value=page_data.improved_cv,
                    placeholder='Your improved CV will appear here...'
                ).props('outlined rows=20 font-family=monospace').classes('w-full mb-4')
                
                # Feedback section
                ui.label('Feedback (Optional):').classes('font-semibold mb-2')
                ui.textarea(
                    placeholder='Any specific changes you want to make? (e.g., "Add more emphasis on Python skills", "Remove outdated experience")',
                    value=page_data.user_feedback or ''
                ).bind_value(page_data, 'user_feedback').props('outlined rows=3').classes('w-full mb-4')
                
                # Action buttons
                with ui.row().classes('w-full justify-center gap-4'):
                    ui.button(
                        'Apply Feedback & Finalize',
                        on_click=lambda: self.finalize_cv(page_data, cv_editor.value)
                    ).props('color=primary')
                    
                    ui.button(
                        'Use As-Is',
                        on_click=lambda: self.finalize_cv(page_data, cv_editor.value, skip_feedback=True)
                    ).props('color=secondary')
    
    @ui.refreshable
    def final_results(self, page_data: CVCreatorPageData) -> None:
        """Final results and download section"""
        if not page_data.final_cv:
            return
            
        with ui.card().classes('w-full max-w-4xl mx-auto mb-4'):
            ui.label('Step 4: Final Results').classes('text-xl font-bold mb-4')
            
            # Final match percentage
            if page_data.match_percentage is not None:
                with ui.row().classes('w-full items-center mb-4'):
                    ui.label('Final Match Score:').classes('font-semibold text-lg')
                    
                    color = 'green' if page_data.match_percentage >= 70 else 'orange' if page_data.match_percentage >= 50 else 'red'
                    ui.label(f'{page_data.match_percentage:.1f}%').classes(f'text-2xl font-bold text-{color}-600 ml-2')
            
            # Addressed gaps
            if page_data.addressed_gaps:
                with ui.column().classes('w-full mb-4'):
                    ui.label('Gaps Addressed:').classes('font-semibold text-lg mb-2 text-green-600')
                    for gap in page_data.addressed_gaps:
                        with ui.row().classes('items-center'):
                            ui.icon('check_circle', color='green')
                            ui.label(gap).classes('ml-2')
            
            # Remaining gaps
            if page_data.remaining_gaps:
                with ui.column().classes('w-full mb-4'):
                    ui.label('Remaining Gaps:').classes('font-semibold text-lg mb-2 text-orange-600')
                    for gap in page_data.remaining_gaps:
                        with ui.row().classes('items-center'):
                            ui.icon('info', color='orange')
                            ui.label(gap).classes('ml-2')
            
            # Download buttons
            with ui.row().classes('w-full justify-center gap-4 mt-6'):
                ui.button(
                    'Download DOCX',
                    on_click=lambda: self.download_cv(page_data, 'docx')
                ).props('color=primary icon=download')
                
                ui.button(
                    'Download TXT',
                    on_click=lambda: self.download_cv(page_data, 'txt')
                ).props('color=secondary icon=download')
            
            # Start over button
            with ui.row().classes('w-full justify-center mt-6'):
                ui.button(
                    'Create Another CV',
                    on_click=lambda: self.reset_app(page_data)
                ).props('color=accent')
    
    async def start_analysis(self, page_data: CVCreatorPageData):
        """Start the CV analysis process"""
        logger.info("=== START_ANALYSIS CALLED ===")
        try:
            page_data.processing = True
            page_data.error = None
            self.upload_section.refresh(page_data)
        
            logger.info("Getting global agent...")
            # Get the agent using our global reference
            agent = get_global_agent()
        
            logger.info(f"Retrieved agent: {agent}")
            logger.info(f"Agent type: {type(agent) if agent else 'None'}")
            logger.info(f"Agent is None: {agent is None}")
        
            if not agent:
                logger.error("Agent is None - initialization failed")
                logger.info("Checking global variable directly...")
                logger.info(f"Direct _GLOBAL_AGENT check: {_GLOBAL_AGENT}")
                logger.info(f"Direct _GLOBAL_AGENT type: {type(_GLOBAL_AGENT) if _GLOBAL_AGENT else 'None'}")
                raise Exception("Agent not initialized - check startup logs")
        
            logger.info("Agent found, creating config...")
            config = {"configurable": {"thread_id": f"cv_session_{id(page_data)}","recursion_limit": 50}}
            logger.info(f"Config: {config}")
        
            # Create initial state
            logger.info("Creating initial state...")
            initial_state = CVCreatorState(
                messages=[HumanMessage(content="Starting CV analysis")],
                uploaded_resume=page_data.uploaded_resume,
                job_description=page_data.job_description,
                current_step="upload",
                processing=True
            )
            logger.info(f"Initial state created: {type(initial_state)}")
        
            logger.info("Invoking agent...")
        
            # Run analysis through the agent
            result = await run.io_bound(agent.invoke, initial_state, config)
        
            logger.info(f"Agent returned result: {result}")
        
            # Update page data with results
            page_data.match_percentage = result.get("match_percentage")
            page_data.identified_gaps = result.get("identified_gaps", [])
            page_data.current_step = result.get("current_step", "analysis_complete")
            page_data.show_results = True
        
            ui.notify('Analysis complete!', type='positive')
        
        except Exception as e:
            page_data.error = str(e)
            logger.error(f"Analysis failed with error: {e}")
            import traceback
            logger.error(f"Full traceback: {traceback.format_exc()}")
            ui.notify(f'Analysis failed: {str(e)}', type='negative')
        finally:
            page_data.processing = False
            self.upload_section.refresh(page_data)
            self.analysis_results.refresh(page_data)
            logger.info("=== START_ANALYSIS COMPLETED ===")
    
    async def generate_cv(self, page_data: CVCreatorPageData):
        """Generate improved CV"""
        try:
            page_data.processing = True
            self.analysis_results.refresh(page_data)
            
            agent = get_global_agent()
            config = {"configurable": {"thread_id": f"cv_session_{id(page_data)}"}}
            
            # Get current state and trigger CV generation
            current_state = agent.get_state(config).values
            current_state["current_step"] = "match_analyzed"
            
            result = await run.io_bound(agent.invoke, current_state, config)
            
            page_data.improved_cv = result.get("improved_cv")
            page_data.show_cv_editor = True
            
            ui.notify('CV generated successfully!', type='positive')
            
        except Exception as e:
            ui.notify(f'CV generation failed: {str(e)}', type='negative')
        finally:
            page_data.processing = False
            self.analysis_results.refresh(page_data)
            self.cv_editor.refresh(page_data)
    
    async def finalize_cv(self, page_data: CVCreatorPageData, cv_content: str, skip_feedback: bool = False):
        """Finalize the CV with optional user feedback"""
        try:
            page_data.processing = True
            self.cv_editor.refresh(page_data)
            
            agent = get_global_agent()
            config = {"configurable": {"thread_id": f"cv_session_{id(page_data)}"}}
            
            # Update state with user edits and feedback
            current_state = agent.get_state(config).values
            current_state["improved_cv"] = cv_content
            current_state["user_feedback"] = page_data.user_feedback if not skip_feedback else None
            current_state["current_step"] = "cv_generated"
            
            result = await run.io_bound(agent.invoke, current_state, config)
            
            page_data.final_cv = result.get("final_cv")
            page_data.match_percentage = result.get("match_percentage")
            page_data.addressed_gaps = result.get("addressed_gaps", [])
            page_data.remaining_gaps = result.get("remaining_gaps", [])
            
            ui.notify('CV finalized!', type='positive')
            
        except Exception as e:
            ui.notify(f'Finalization failed: {str(e)}', type='negative')
        finally:
            page_data.processing = False
            self.cv_editor.refresh(page_data)
            self.final_results.refresh(page_data)
    
    def download_cv(self, page_data: CVCreatorPageData, format_type: str):
        """Generate and download CV file"""
        if not page_data.final_cv:
            ui.notify('No CV to download', type='negative')
            return
        
        try:
            if format_type == 'docx':
                file_content = CVGenerator.create_docx_from_text(page_data.final_cv)
                filename = "improved_cv.docx"
                media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            else:
                file_content = CVGenerator.create_text_file(page_data.final_cv)
                filename = "improved_cv.txt"
                media_type = "text/plain"
            
            ui.download(file_content, filename, media_type=media_type)
            ui.notify(f'Downloaded {filename}', type='positive')
            
        except Exception as e:
            ui.notify(f'Download failed: {str(e)}', type='negative')
    
    def reset_app(self, page_data: CVCreatorPageData):
        """Reset the application for a new CV"""
        # Clear all data
        page_data.__init__()
        
        # Refresh all sections
        self.upload_section.refresh(page_data)
        self.analysis_results.refresh(page_data)
        self.cv_editor.refresh(page_data)
        self.final_results.refresh(page_data)
        
        ui.notify('Ready for new CV creation', type='info')


async def cv_creator_page(request: Request):
    """Main CV creator page"""
    # Initialize page data
    page_data = CVCreatorPageData()
    refreshables = Refreshables()
    
    # Page styling
    ui.add_css("""
        .max-w-4xl { max-width: 56rem; }
        .font-mono { font-family: monospace; }
    """)
    
    # Header
    with ui.header().classes('bg-primary text-white'):
        with ui.row().classes('w-full max-w-6xl mx-auto items-center'):
            ui.label('AI CV Creator Agent').classes('text-2xl font-bold')
            ui.space()
            ui.label('Powered by LangGraph & Fireworks AI').classes('text-sm')
    
    # Main content
    with ui.column().classes('w-full max-w-6xl mx-auto p-4 gap-6'):
        # App description
        with ui.card().classes('w-full max-w-4xl mx-auto'):
            ui.markdown("""
            ## Welcome to AI CV Creator Agent
            
            Transform your resume to match any job description with AI-powered analysis and optimization.
            
            **How it works:**
            1. **Upload** your current resume and paste the target job description
            2. **Analyze** match score and identify gaps between your CV and job requirements  
            3. **Generate** an improved, ATS-compliant CV that addresses the gaps
            4. **Review & Edit** the generated CV with optional feedback
            5. **Download** your optimized CV in DOCX or TXT format
            """)
        
        # Error display
        if page_data.error:
            ui.notify(page_data.error, type='negative')
        
        # Render sections - REMOVE await keywords
        refreshables.upload_section(page_data)
        refreshables.analysis_results(page_data)
        refreshables.cv_editor(page_data)
        refreshables.final_results(page_data)
    
    # Footer
    with ui.footer().classes('bg-gray-100'):
        with ui.row().classes('w-full max-w-6xl mx-auto justify-center p-4'):
            ui.markdown('Built with [NiceGUI](https://nicegui.io), [LangGraph](https://langchain-ai.github.io/langgraph/), and [Fireworks AI](https://fireworks.ai)')


def init_cv_app(fastapi_app: FastAPI) -> None:
    """Initialize the CV creator app"""
    ui.page('/', title='AI CV Creator Agent', response_timeout=60)(cv_creator_page)
    ui.run_with(fastapi_app, mount_path='/')