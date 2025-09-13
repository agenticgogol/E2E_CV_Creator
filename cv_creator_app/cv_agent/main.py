import os
import uvicorn
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from nicegui import app

from cv_agent.agent import build_cv_agent

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""
    
    logger.info("Starting FastAPI app creation...")
    
    # Create FastAPI app
    fastapi_app = FastAPI(
        title="AI CV Creator Agent",
        description="Transform your resume to match job descriptions with AI-powered analysis",
        version="1.0.0"
    )
    
    # Add CORS middleware
    fastapi_app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Initialize the CV agent
    try:
        logger.info("Building CV agent...")
        agent = build_cv_agent(local_memory=True)
        logger.info(f"Agent created successfully: {type(agent)}")
        logger.info(f"Agent object ID: {id(agent)}")
        
        # Set the global agent reference in chat_app
        logger.info("Importing set_global_agent function...")
        from cv_agent.chat_app import set_global_agent
        logger.info("Setting global agent...")
        set_global_agent(agent)
        
        # Verify the agent was set
        from cv_agent.chat_app import get_global_agent
        stored_agent = get_global_agent()
        logger.info(f"Stored agent verification: {type(stored_agent)}")
        logger.info(f"Stored agent ID: {id(stored_agent) if stored_agent else 'None'}")
        logger.info(f"Agent match: {agent is stored_agent}")
        
        print("✅ CV Agent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize CV Agent: {e}")
        import traceback
        traceback.print_exc()
        print(f"❌ Failed to initialize CV Agent: {e}")
        raise e
    
    # Initialize NiceGUI app (import after setting agent)
    logger.info("Initializing NiceGUI app...")
    from cv_agent.chat_app import init_cv_app
    init_cv_app(fastapi_app)
    logger.info("NiceGUI app initialized")
    
    # Health check endpoint
    @fastapi_app.get("/health")
    async def health_check():
        from cv_agent.chat_app import get_global_agent
        agent = get_global_agent()
        return {
            "status": "healthy",
            "service": "cv-creator-agent",
            "version": "1.0.0",
            "agent_initialized": agent is not None,
            "agent_type": str(type(agent)) if agent else None
        }
    
    # Agent status endpoint
    @fastapi_app.get("/agent/status")
    async def agent_status():
        from cv_agent.chat_app import get_global_agent
        agent = get_global_agent()
        logger.info(f"Agent status check - Agent: {type(agent) if agent else 'None'}")
        return {
            "agent_initialized": agent is not None,
            "agent_type": "LangGraph CV Creator" if agent else None,
            "agent_class": str(type(agent)) if agent else None
        }
    
    # Debug endpoint
    @fastapi_app.get("/debug/agent")
    async def debug_agent():
        """Debug endpoint to check agent status"""
        from cv_agent.chat_app import get_global_agent, _GLOBAL_AGENT
    
        agent = get_global_agent()
        logger.info(f"Debug endpoint - Agent: {type(agent) if agent else 'None'}")
    
        return {
            "global_agent_function": agent is not None,
            "global_agent_type": str(type(agent)) if agent else None,
            "global_agent_id": id(agent) if agent else None,
            "direct_global_check": _GLOBAL_AGENT is not None,
            "direct_global_type": str(type(_GLOBAL_AGENT)) if _GLOBAL_AGENT else None,
            "direct_global_id": id(_GLOBAL_AGENT) if _GLOBAL_AGENT else None,
            "agents_match": agent is _GLOBAL_AGENT if agent and _GLOBAL_AGENT else False
        }
    
    logger.info("FastAPI app creation completed")
    return fastapi_app


def get_agent():
    """Get the global agent instance - for backwards compatibility"""
    logger.info("get_agent() called from main.py")
    from cv_agent.chat_app import get_global_agent
    agent = get_global_agent()
    logger.info(f"get_agent() returning: {type(agent) if agent else 'None'}")
    return agent


def main():
    """Main application entry point"""
    # Validate environment variables
    required_env_vars = ["FIREWORKS_API_KEY"]
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {missing_vars}")
        print("Please set these variables before running the application.")
        return
    
    # Get configuration
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8080))
    environment = os.getenv("ENVIRONMENT", "development")
    
    print(f"🚀 Starting CV Creator Agent on {host}:{port}")
    print(f"📝 Environment: {environment}")
    
    # Create the app
    fastapi_app = create_app()
    
    logger.info(f"About to start uvicorn with environment: {environment}")
    logger.info(f"Host: {host}, Port: {port}")
    
    # Run the application
    if environment == "development":
        logger.info("Starting in development mode...")
        uvicorn.run(
            fastapi_app,
            host=host,
            port=port,
            reload=False,
            log_level="info"
        )
    else:
        logger.info("Starting in production mode...")
        uvicorn.run(
            fastapi_app,
            host=host,
            port=port,
            log_level="info"  # Changed from "warning" to "info" so you can see startup logs
        )


if __name__ == "__main__":
    main()