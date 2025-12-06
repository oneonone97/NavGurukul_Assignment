"""
AI-Driven Automated Interviewer for Project Presentations
Main application entry point
"""

import asyncio
import logging
import sys
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Add the project root to Python path for proper imports
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import modules with proper path handling
from src.interview.interviewer import Interviewer
from src.ui.api import create_api_router

# Import settings from config directory at project root
import sys
import os
config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config')
if config_path not in sys.path:
    sys.path.insert(0, config_path)

from settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import session manager
from src.utils.session_manager import session_manager

# Create FastAPI app
app = FastAPI(
    title="AI Interviewer",
    description="Automated interviewer for project presentations",
    version="1.0.0"
)

# Initialize interviewer first (needed for WebSocket routes)
interviewer = Interviewer()

# Set up question callback to notify connected clients
def setup_question_callback():
    """Set up the question callback to notify connected clients"""
    async def question_callback(question_text: str):
        """Callback function that gets called when a question is asked"""
        session = interviewer.get_current_session()
        if session:
            await notify_question_asked(session.session_id, question_text)

    interviewer.set_question_callback(question_callback)

# HTTP Polling routes for real-time communication
logger.info("Setting up HTTP polling for real-time communication...")

# Import the message queue and manager
from src.ui.api import message_queue, manager, notify_transcription

@app.post("/ws/interviewer/{session_id}/connect")
async def connect_interviewer_http(session_id: str):
    """HTTP endpoint to simulate WebSocket connection for interviewer"""
    try:
        session = interviewer.get_current_session()
        if not session or session.session_id != session_id:
            from fastapi import HTTPException
            raise HTTPException(status_code=404, detail="Session not found")

        manager.connect_interviewer(session_id)

        # Set up transcription callback to notify interviewer about transcriptions
        def transcription_callback(transcription_text: str):
            asyncio.create_task(notify_transcription(session_id, transcription_text))

        interviewer.set_transcription_callback(transcription_callback)

        # Send welcome message via message queue
        await manager.send_to_interviewer(session_id, {
            "type": "connected",
            "message": "Connected to interviewer interface",
            "session_id": session_id
        })

        return {"status": "connected", "message": "Interviewer connected successfully"}

    except Exception as e:
        logger.error(f"Error connecting interviewer: {e}")
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail="Failed to connect interviewer")

@app.post("/ws/student/{session_id}/connect")
async def connect_student_http(session_id: str):
    """HTTP endpoint to simulate WebSocket connection for student"""
    try:
        session = interviewer.get_current_session()
        if not session or session.session_id != session_id:
            from fastapi import HTTPException
            raise HTTPException(status_code=404, detail="Session not found")

        manager.connect_student(session_id)

        # Send welcome message via message queue
        await manager.send_to_student(session_id, {
            "type": "connected",
            "message": "Connected to student interface",
            "session_id": session_id
        })

        return {"status": "connected", "message": "Student connected successfully"}

    except Exception as e:
        logger.error(f"Error connecting student: {e}")
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail="Failed to connect student")

logger.info("HTTP polling routes registered successfully")

# Add CORS middleware for HTTP polling
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000", "http://127.0.0.1:3000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)
logger.info("✅ CORS middleware enabled for HTTP polling")

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting AI Interviewer...")
    await interviewer.initialize()
    # Set up the question callback after initialization
    setup_question_callback()

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down AI Interviewer...")
    await interviewer.cleanup()

# Test endpoint to verify HTTP polling works
@app.get("/test-polling/{session_id}")
async def test_polling_route(session_id: str):
    """Test endpoint to verify HTTP polling system works"""
    return {
        "message": f"HTTP polling available for session {session_id}",
        "endpoints": {
            "connect_interviewer": f"/ws/interviewer/{session_id}/connect",
            "connect_student": f"/ws/student/{session_id}/connect",
            "interviewer_messages": f"/api/sessions/{session_id}/messages/interviewer",
            "student_messages": f"/api/sessions/{session_id}/messages/student"
        }
    }

# Include API routes
app.include_router(create_api_router(interviewer), prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
