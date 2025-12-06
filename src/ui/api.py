"""
FastAPI endpoints and WebSocket handlers for the interviewer
"""

import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from ..interview.interviewer import Interviewer
from ..interview.session import InterviewSession, InterviewState

logger = logging.getLogger(__name__)


class CreateSessionRequest(BaseModel):
    """Request model for creating a new session"""
    student_name: str = Field(alias="studentName")
    project_title: str = Field(alias="projectTitle")


class MessageQueue:
    """HTTP-based message queue for real-time communication"""

    def __init__(self):
        self.messages: Dict[str, List[Dict[str, Any]]] = {}
        self.max_messages_per_session = 100

    def add_message(self, session_id: str, message: Dict[str, Any]):
        """Add a message to the queue for a session"""
        if session_id not in self.messages:
            self.messages[session_id] = []

        # Add timestamp if not present
        if "timestamp" not in message:
            message["timestamp"] = datetime.now().isoformat()

        self.messages[session_id].append(message)

        # Keep only the most recent messages
        if len(self.messages[session_id]) > self.max_messages_per_session:
            self.messages[session_id] = self.messages[session_id][-self.max_messages_per_session:]

        logger.info(f"Message added to queue for session {session_id}: {message.get('type', 'unknown')}")

    def get_messages(self, session_id: str, since_timestamp: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get messages for a session since a specific timestamp"""
        if session_id not in self.messages:
            return []

        messages = self.messages[session_id]

        if since_timestamp:
            try:
                since_time = datetime.fromisoformat(since_timestamp)
                # Filter messages with timestamp greater than since_timestamp
                filtered_messages = []
                for msg in messages:
                    msg_timestamp_str = msg.get("timestamp", "")
                    if msg_timestamp_str:
                        try:
                            msg_timestamp = datetime.fromisoformat(msg_timestamp_str.replace('Z', '+00:00'))
                            if msg_timestamp > since_time:
                                filtered_messages.append(msg)
                        except (ValueError, TypeError):
                            # If timestamp parsing fails, skip this message
                            continue
                messages = filtered_messages
            except (ValueError, TypeError) as e:
                # If timestamp parsing fails, return all messages
                logger.warning(f"Failed to parse since_timestamp {since_timestamp}: {e}")
                pass

        return messages

    def clear_session(self, session_id: str):
        """Clear all messages for a session"""
        if session_id in self.messages:
            del self.messages[session_id]
            logger.info(f"Cleared message queue for session {session_id}")


# Global message queue
message_queue = MessageQueue()


class ConnectionManager:
    """Manage HTTP-based connections and message routing"""

    def __init__(self):
        self.active_sessions: Dict[str, bool] = {}  # Track active sessions
        self.interviewer_connected: Dict[str, bool] = {}
        self.student_connected: Dict[str, bool] = {}

    def connect_interviewer(self, session_id: str):
        """Mark interviewer as connected for session"""
        self.active_sessions[session_id] = True
        self.interviewer_connected[session_id] = True
        logger.info(f"Interviewer connected for session {session_id}")

    def connect_student(self, session_id: str):
        """Mark student as connected for session"""
        self.active_sessions[session_id] = True
        self.student_connected[session_id] = True
        logger.info(f"Student connected for session {session_id}")

    def disconnect_interviewer(self, session_id: str):
        """Mark interviewer as disconnected"""
        self.interviewer_connected[session_id] = False
        logger.info(f"Interviewer disconnected for session {session_id}")

    def disconnect_student(self, session_id: str):
        """Mark student as disconnected"""
        self.student_connected[session_id] = False
        logger.info(f"Student disconnected for session {session_id}")

    async def send_to_interviewer(self, session_id: str, message: Dict[str, Any]):
        """Send message to interviewer via message queue"""
        if self.interviewer_connected.get(session_id, False):
            message_queue.add_message(f"{session_id}_interviewer", message)
            logger.info(f"Message queued for interviewer in session {session_id}")

    async def send_to_student(self, session_id: str, message: Dict[str, Any]):
        """Send message to student via message queue"""
        if self.student_connected.get(session_id, False):
            message_queue.add_message(f"{session_id}_student", message)
            logger.info(f"Message queued for student in session {session_id}")

    async def broadcast_session_update(self, session_id: str, update_data: Dict[str, Any]):
        """Broadcast session updates to both interviewer and student"""
        await self.send_to_interviewer(session_id, {
            "type": "session_update",
            "data": update_data
        })

        await self.send_to_student(session_id, {
            "type": "session_update",
            "data": update_data
        })


# Global connection manager
manager = ConnectionManager()


def create_api_router(interviewer: Interviewer) -> APIRouter:
    """Create FastAPI router with all endpoints"""

    router = APIRouter()

    @router.post("/sessions")
    async def create_session(request: CreateSessionRequest):
        """Create a new interview session"""
        try:
            logger.info(f"Creating session for {request.student_name} - {request.project_title}")

            # Check if interviewer is initialized
            if not interviewer:
                logger.error("Interviewer object is None")
                raise HTTPException(status_code=500, detail="Interviewer not initialized")

            # Create the session
            session = interviewer.create_session(request.student_name, request.project_title)

            # Validate session was created
            if not session:
                logger.error("create_session returned None")
                raise HTTPException(status_code=500, detail="Session creation failed")

            # Validate required attributes
            if not hasattr(session, 'session_id') or not session.session_id:
                logger.error("Session missing session_id")
                raise HTTPException(status_code=500, detail="Invalid session created")

            # Store session in persistence layer
            session_data = {
                "session_id": session.session_id,
                "student_name": session.student_name,
                "project_title": session.project_title,
                "status": session.current_state.value if hasattr(session, 'current_state') else "unknown",
                "created_at": session.start_time.isoformat() if hasattr(session, 'start_time') and session.start_time else None,
                "interviewer": {
                    "name": "AI Interviewer System",
                    "version": "1.0.0"
                }
            }

            # Persist the session
            try:
                from src.utils.session_manager import session_manager
                session_manager.create_session_record(session_data)
                logger.info(f"Session persisted to storage: {session.session_id}")
            except Exception as e:
                logger.error(f"Failed to persist session: {e}")
                # Continue even if persistence fails

            logger.info(f"Session created successfully: {session.session_id}")

            # Return response
            return {
                "session_id": session.session_id,
                "student_name": session.student_name,
                "project_title": session.project_title,
                "status": session.current_state.value if hasattr(session, 'current_state') else "unknown",
                "created_at": session.start_time.isoformat() if hasattr(session, 'start_time') and session.start_time else None
            }

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error creating session: {e}")
            logger.error(f"Exception type: {type(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            raise HTTPException(status_code=500, detail=f"Failed to create session: {str(e)}")

    @router.get("/sessions/{session_id}")
    async def get_session(session_id: str):
        """Get session information"""
        session = interviewer.get_current_session()
        if not session or session.session_id != session_id:
            raise HTTPException(status_code=404, detail="Session not found")

        return {
            "session_id": session.session_id,
            "student_name": session.student_name,
            "project_title": session.project_title,
            "status": session.current_state.value,
            "questions_asked": len(session.questions),
            "content_items": len(session.presentation_content)
        }

    @router.post("/sessions/{session_id}/start")
    async def start_interview(session_id: str):
        """Start the interview"""
        try:
            session = interviewer.get_current_session()
            if not session or session.session_id != session_id:
                raise HTTPException(status_code=404, detail="Session not found")

            if session.current_state != InterviewState.WAITING:
                raise HTTPException(status_code=400, detail="Session not in waiting state")

            await interviewer.start_interview(session)

            # Notify connections
            await manager.broadcast_session_update(session_id, {
                "status": "presenting",
                "message": "Interview started - begin your presentation"
            })

            return {"message": "Interview started successfully"}

        except Exception as e:
            logger.error(f"Error starting interview: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            error_detail = str(e) if str(e) else "Failed to start interview"
            raise HTTPException(status_code=500, detail=error_detail)

    @router.post("/sessions/{session_id}/stop")
    async def stop_interview(session_id: str):
        """Stop the interview"""
        try:
            await interviewer.stop_interview()

            # Notify connections
            await manager.broadcast_session_update(session_id, {
                "status": "completed",
                "message": "Interview completed"
            })

            return {"message": "Interview stopped successfully"}

        except Exception as e:
            logger.error(f"Error stopping interview: {e}")
            raise HTTPException(status_code=500, detail="Failed to stop interview")

    @router.post("/sessions/{session_id}/connect/interviewer")
    async def connect_interviewer(session_id: str):
        """Connect interviewer to session (HTTP polling)"""
        try:
            session = interviewer.get_current_session()
            if not session or session.session_id != session_id:
                raise HTTPException(status_code=404, detail="Session not found")

            manager.connect_interviewer(session_id)

            # Send welcome message
            await manager.send_to_interviewer(session_id, {
                "type": "connected",
                "message": "Connected to interviewer interface",
                "session_id": session_id
            })

            return {"status": "connected", "message": "Interviewer connected successfully"}

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error connecting interviewer: {e}")
            raise HTTPException(status_code=500, detail="Failed to connect interviewer")

    @router.post("/sessions/{session_id}/connect/student")
    async def connect_student(session_id: str):
        """Connect student to session (HTTP polling)"""
        try:
            session = interviewer.get_current_session()
            if not session or session.session_id != session_id:
                raise HTTPException(status_code=404, detail="Session not found")

            manager.connect_student(session_id)

            # Send welcome message
            await manager.send_to_student(session_id, {
                "type": "connected",
                "message": "Connected to student interface",
                "session_id": session_id
            })

            return {"status": "connected", "message": "Student connected successfully"}

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error connecting student: {e}")
            raise HTTPException(status_code=500, detail="Failed to connect student")

    @router.get("/sessions/{session_id}/messages/interviewer")
    async def get_interviewer_messages(session_id: str, since: Optional[str] = None):
        """Get messages for interviewer (HTTP polling)"""
        try:
            messages = message_queue.get_messages(f"{session_id}_interviewer", since)
            return {"messages": messages, "count": len(messages)}
        except Exception as e:
            logger.error(f"Error getting interviewer messages: {e}")
            raise HTTPException(status_code=500, detail="Failed to get messages")

    @router.get("/sessions/{session_id}/messages/student")
    async def get_student_messages(session_id: str, since: Optional[str] = None):
        """Get messages for student (HTTP polling)"""
        try:
            messages = message_queue.get_messages(f"{session_id}_student", since)
            return {"messages": messages, "count": len(messages)}
        except Exception as e:
            logger.error(f"Error getting student messages: {e}")
            raise HTTPException(status_code=500, detail="Failed to get messages")

    @router.post("/sessions/{session_id}/messages/interviewer")
    async def send_interviewer_message(session_id: str, message: Dict[str, Any]):
        """Send message from interviewer"""
        try:
            # Add sender info
            message["sender"] = "interviewer"
            message["session_id"] = session_id

            # Route to appropriate recipient based on message type
            if message.get("type") == "question":
                await manager.send_to_student(session_id, message)
            elif message.get("type") == "command":
                # Handle commands internally
                pass
            else:
                # Broadcast to all
                await manager.broadcast_session_update(session_id, message)

            return {"status": "sent", "message": "Message sent successfully"}

        except Exception as e:
            logger.error(f"Error sending interviewer message: {e}")
            raise HTTPException(status_code=500, detail="Failed to send message")

    @router.post("/sessions/{session_id}/messages/student")
    async def send_student_message(session_id: str, message: Dict[str, Any]):
        """Send message from student"""
        try:
            # Add sender info
            message["sender"] = "student"
            message["session_id"] = session_id

            # Route to interviewer
            await manager.send_to_interviewer(session_id, message)

            return {"status": "sent", "message": "Message sent successfully"}

        except Exception as e:
            logger.error(f"Error sending student message: {e}")
            raise HTTPException(status_code=500, detail="Failed to send message")

    @router.get("/sessions/{session_id}/report")
    async def get_report(session_id: str):
        """Get the final evaluation report"""
        try:
            report = interviewer.get_session_report(session_id)
            if not report:
                raise HTTPException(status_code=404, detail="Report not found")

            return report

        except Exception as e:
            logger.error(f"Error getting report: {e}")
            raise HTTPException(status_code=500, detail="Failed to get report")

    @router.get("/sessions/{session_id}/status")
    async def get_session_status(session_id: str):
        """Get current session status"""
        session = interviewer.get_current_session()
        if not session or session.session_id != session_id:
            return {"status": "not_found"}

        return {
            "status": session.current_state.value,
            "questions_asked": len(session.questions),
            "content_items": len(session.presentation_content),
            "start_time": session.start_time.isoformat() if session.start_time else None
        }

    # HTTP polling endpoints replace WebSocket functionality
    # for real-time communication without CORS issues

    @router.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {"status": "healthy", "service": "ai_interviewer"}

    @router.post("/debug")
    async def debug_endpoint(data: Dict[str, Any]):
        """Debug endpoint to test request handling"""
        logger.info(f"Debug request received: {data}")
        return {"received": data, "status": "ok"}

    return router


# Utility functions for the interviewer to communicate with connected clients
async def notify_question_asked(session_id: str, question: str):
    """Notify connected clients that a question was asked"""
    await manager.send_to_student(session_id, {
        "type": "question",
        "data": {"question": question, "timestamp": datetime.now().isoformat()},
        "timestamp": datetime.now().isoformat()
    })

    await manager.send_to_interviewer(session_id, {
        "type": "question_asked",
        "data": {"question": question, "timestamp": datetime.now().isoformat()},
        "timestamp": datetime.now().isoformat()
    })


async def notify_content_detected(session_id: str, content_info: Dict[str, Any]):
    """Notify interviewer about detected content"""
    await manager.send_to_interviewer(session_id, {
        "type": "content_detected",
        "data": content_info,
        "timestamp": datetime.now().isoformat()
    })


async def notify_transcription(session_id: str, transcription: str):
    """Notify interviewer about speech transcription"""
    await manager.send_to_interviewer(session_id, {
        "type": "transcription",
        "data": {"text": transcription, "timestamp": datetime.now().isoformat()},
        "timestamp": datetime.now().isoformat()
    })


async def notify_evaluation_complete(session_id: str, evaluation: Dict[str, Any]):
    """Notify about completed evaluation"""
    await manager.send_to_interviewer(session_id, {
        "type": "evaluation_complete",
        "data": evaluation,
        "timestamp": datetime.now().isoformat()
    })

    await manager.send_to_student(session_id, {
        "type": "interview_complete",
        "data": {"message": "Interview completed. Check your results!", "timestamp": datetime.now().isoformat()},
        "timestamp": datetime.now().isoformat()
    })
