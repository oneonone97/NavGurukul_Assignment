"""
Session persistence manager for storing and retrieving interview sessions
"""

import json
import os
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class SessionManager:
    """Manages session persistence using JSON storage"""

    def __init__(self, storage_path: str = "data/sessions"):
        self.storage_path = storage_path
        self._ensure_storage_directory()

    def _ensure_storage_directory(self):
        """Ensure the storage directory exists"""
        try:
            os.makedirs(self.storage_path, exist_ok=True)
            logger.info(f"Session storage directory ensured: {self.storage_path}")
        except Exception as e:
            logger.error(f"Failed to create session storage directory: {e}")
            raise

    def _get_session_file_path(self, session_id: str) -> str:
        """Get the file path for a session"""
        return os.path.join(self.storage_path, f"{session_id}.json")

    def create_session_record(self, session_data: Dict[str, Any]) -> str:
        """
        Create a new session record and store it

        Args:
            session_data: Dictionary containing session information

        Returns:
            session_id: The ID of the created session
        """
        try:
            # Generate session ID if not provided
            session_id = session_data.get('session_id', str(uuid.uuid4()))
            session_data['session_id'] = session_id

            # Add metadata
            session_data['created_at'] = datetime.now().isoformat()
            session_data['updated_at'] = datetime.now().isoformat()
            session_data['status'] = 'active'

            # Store the session
            file_path = self._get_session_file_path(session_id)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2)

            logger.info(f"Session record created: {session_id}")
            return session_id

        except Exception as e:
            logger.error(f"Failed to create session record: {e}")
            raise

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a session by ID

        Args:
            session_id: The ID of the session to retrieve

        Returns:
            Session data dictionary if found, None otherwise
        """
        try:
            file_path = self._get_session_file_path(session_id)
            if not os.path.exists(file_path):
                return None

            with open(file_path, 'r', encoding='utf-8') as f:
                session_data = json.load(f)

            logger.info(f"Session retrieved: {session_id}")
            return session_data

        except Exception as e:
            logger.error(f"Failed to retrieve session {session_id}: {e}")
            return None

    def update_session(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update an existing session

        Args:
            session_id: The ID of the session to update
            updates: Dictionary of updates to apply

        Returns:
            True if update was successful, False otherwise
        """
        try:
            session_data = self.get_session(session_id)
            if not session_data:
                return False

            # Apply updates
            session_data.update(updates)
            session_data['updated_at'] = datetime.now().isoformat()

            # Store updated session
            file_path = self._get_session_file_path(session_id)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2)

            logger.info(f"Session updated: {session_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to update session {session_id}: {e}")
            return False

    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session

        Args:
            session_id: The ID of the session to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        try:
            file_path = self._get_session_file_path(session_id)
            if not os.path.exists(file_path):
                return False

            os.remove(file_path)
            logger.info(f"Session deleted: {session_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {e}")
            return False

    def list_sessions(self) -> Dict[str, Dict[str, Any]]:
        """
        List all available sessions

        Returns:
            Dictionary of session_id -> session_data for all sessions
        """
        try:
            sessions = {}
            if not os.path.exists(self.storage_path):
                return sessions

            for filename in os.listdir(self.storage_path):
                if filename.endswith('.json'):
                    session_id = filename[:-5]  # Remove .json extension
                    session_data = self.get_session(session_id)
                    if session_data:
                        sessions[session_id] = session_data

            logger.info(f"Found {len(sessions)} sessions")
            return sessions

        except Exception as e:
            logger.error(f"Failed to list sessions: {e}")
            return {}

    def get_active_session(self) -> Optional[Dict[str, Any]]:
        """
        Get the most recently created active session

        Returns:
            Most recent active session data, or None if none found
        """
        try:
            sessions = self.list_sessions()
            if not sessions:
                return None

            # Find the most recently created active session
            active_sessions = [
                s for s in sessions.values()
                if s.get('status') == 'active' and 'created_at' in s
            ]

            if not active_sessions:
                return None

            # Return the most recent session
            most_recent = max(
                active_sessions,
                key=lambda x: x['created_at']
            )

            logger.info(f"Active session found: {most_recent['session_id']}")
            return most_recent

        except Exception as e:
            logger.error(f"Failed to get active session: {e}")
            return None

# Global session manager instance
session_manager = SessionManager()