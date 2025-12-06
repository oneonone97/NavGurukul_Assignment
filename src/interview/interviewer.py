"""
Main interviewer logic and orchestration
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
import uuid
import threading

from .session import InterviewSession, InterviewState, InterviewManager
from ..vision.screen_capture import ScreenCapture
from ..vision.ocr_engine import OCREngine
from ..vision.content_analyzer import ContentAnalyzer
from ..speech.speech_capture import SpeechCapture
from ..speech.speech_transcription import SpeechTranscription
from ..speech.text_to_speech import TextToSpeech
from ..ai.question_generator import QuestionGenerator, QuestionType

logger = logging.getLogger(__name__)


class Interviewer:
    """Main interviewer class that orchestrates the entire interview process"""

    def __init__(self):
        self.interview_manager = InterviewManager()
        self.current_session: Optional[InterviewSession] = None

        # Core components
        self.screen_capture: Optional[ScreenCapture] = None
        self.ocr_engine: Optional[OCREngine] = None
        self.content_analyzer: Optional[ContentAnalyzer] = None
        self.speech_capture: Optional[SpeechCapture] = None
        self.speech_transcription: Optional[SpeechTranscription] = None
        self.text_to_speech: Optional[TextToSpeech] = None
        self.question_generator: Optional[QuestionGenerator] = None

        # Interview settings
        self.max_questions = 10
        self.question_interval = 60  # seconds between questions
        self.response_timeout = 120  # seconds to wait for response

        # Callbacks
        self.on_question_asked: Optional[Callable[[str], None]] = None
        self.on_content_update: Optional[Callable[[Dict[str, Any]], None]] = None
        self.on_transcription_update: Optional[Callable[[str], None]] = None

        # Control flags
        self.is_running = False
        self.is_initialized = False
        self.content_collection_task: Optional[asyncio.Task] = None
        self.interview_flow_task: Optional[asyncio.Task] = None
        self.state_lock = threading.Lock()

    async def initialize(self):
        """Initialize all components"""
        try:
            logger.info("Initializing interviewer components...")

            # Initialize vision components
            self.screen_capture = ScreenCapture(fps=1)  # Conservative frame rate
            self.ocr_engine = OCREngine()
            await self.ocr_engine.initialize()  # Initialize DeepSeek-OCR
            self.content_analyzer = ContentAnalyzer()

            # Initialize speech components
            self.speech_capture = SpeechCapture()
            self.speech_transcription = SpeechTranscription(model_size="base")
            
            # Initialize TTS (Text-to-Speech) - using pyttsx3 for offline use
            # For OpenAI TTS, use: TextToSpeech(method="openai", api_key=your_api_key)
            try:
                self.text_to_speech = TextToSpeech(method="pyttsx3")
                logger.info("TTS initialized successfully")
            except Exception as e:
                logger.warning(f"TTS initialization failed: {e}. Questions will be text-only.")

            # Initialize AI components
            self.question_generator = QuestionGenerator()

            # Initialize async components
            await self.speech_transcription.initialize()

            # Mark as initialized
            self.is_initialized = True

            logger.info("All components initialized successfully")

        except Exception as e:
            logger.error(f"Initialization error: {e}")
            import traceback
            logger.error(f"Initialization traceback: {traceback.format_exc()}")
            self.is_initialized = False
            raise

    async def cleanup(self):
        """Clean up resources"""
        logger.info("Cleaning up interviewer resources...")

        self.is_running = False

        # Cancel tasks
        if self.content_collection_task:
            self.content_collection_task.cancel()
        if self.interview_flow_task:
            self.interview_flow_task.cancel()

        # Stop capture components
        if self.screen_capture:
            self.screen_capture.stop_capture()
        if self.speech_capture:
            self.speech_capture.stop_listening()

        logger.info("Cleanup completed")

    def create_session(self, student_name: str, project_title: str) -> InterviewSession:
        """Create a new interview session"""
        self.current_session = self.interview_manager.create_session(student_name, project_title)
        logger.info(f"Created session for {student_name}: {project_title}")
        return self.current_session

    async def start_interview(self, session: InterviewSession):
        """Start the interview process"""
        with self.state_lock:
            if not session or session.current_state != InterviewState.WAITING:
                raise ValueError(f"Invalid session state for starting interview. Current state: {session.current_state if session else 'None'}")

            # Check if already running
            if self.is_running:
                raise ValueError("Interview is already running")

            self.current_session = session
            self.is_running = True

        logger.info(f"Starting interview for session {session.session_id}")

        try:
            # Check if interviewer is initialized
            if not self.is_initialized:
                raise ValueError("Interviewer not initialized. Components may not be ready. Ensure interviewer.initialize() was called.")

            # Validate components are initialized
            if not self.screen_capture:
                raise ValueError("Screen capture not initialized. Call interviewer.initialize() first.")
            if not self.ocr_engine:
                raise ValueError("OCR engine not initialized. Call interviewer.initialize() first.")
            if not self.speech_capture:
                raise ValueError("Speech capture not initialized. Call interviewer.initialize() first.")
            if not self.content_analyzer:
                raise ValueError("Content analyzer not initialized. Call interviewer.initialize() first.")
            if not self.question_generator:
                raise ValueError("Question generator not initialized. Call interviewer.initialize() first.")

            logger.info("All components validated, starting background tasks...")

            # Start content collection
            self.content_collection_task = asyncio.create_task(self._collect_content())
            logger.info("Content collection task started")

            # Start interview flow
            self.interview_flow_task = asyncio.create_task(self._run_interview_flow())
            logger.info("Interview flow task started")

            # Start speech capture
            try:
                self.speech_capture.start_listening()
                logger.info("Speech capture started")
            except Exception as e:
                logger.warning(f"Speech capture failed to start: {e}. Continuing without speech capture.")

            # Update session state (thread-safe)
            with self.state_lock:
                if self.current_session:  # Double-check in case of race condition
                    self.current_session.current_state = InterviewState.PRESENTING
                    logger.info(f"Session state updated to: {InterviewState.PRESENTING.value}")

        except Exception as e:
            logger.error(f"Error starting interview: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            self.is_running = False
            await self.cleanup()
            raise

    async def stop_interview(self):
        """Stop the current interview"""
        if not self.current_session:
            return

        logger.info(f"Stopping interview for session {self.current_session.session_id}")

        self.is_running = False

        # Wait for tasks to complete
        if self.content_collection_task:
            await self.content_collection_task
        if self.interview_flow_task:
            await self.interview_flow_task

        # Stop capture
        if self.speech_capture:
            self.speech_capture.stop_listening()

        # Complete session
        self.interview_manager.end_session(self.current_session.session_id)
        self.current_session = None

    async def _collect_content(self):
        """Continuously collect and analyze presentation content"""
        if not self.screen_capture or not self.current_session:
            return

        logger.info("Starting content collection")

        # Set up screen capture callback - use thread-safe approach
        def process_frame_sync(frame):
            if not self.is_running:
                return

            try:
                # Use synchronous OCR extraction to avoid event loop issues
                ocr_result = self.ocr_engine.extract_text_combined(frame)

                # Debug logging for content detection
                logger.info(f"OCR result: {len(ocr_result.get('text', ''))} characters, "
                          f"engine: {ocr_result.get('engine', 'unknown')}, "
                          f"confidence: {ocr_result.get('confidence', 0)}")

                if ocr_result.get("text", "").strip():
                    # Analyze content
                    analysis = self.content_analyzer.analyze_image(
                        frame,
                        ocr_result["text"]
                    )

                    # Add to session (thread-safe)
                    with self.state_lock:
                        if self.current_session:
                            from .session import PresentationContent
                            content = PresentationContent(
                                timestamp=datetime.now(),
                                content_type=analysis.content_type.value,
                                text_content=analysis.extracted_text,
                                key_elements=analysis.key_elements,
                                confidence=analysis.confidence,
                                description=analysis.description
                            )

                            self.current_session.add_presentation_content(content)

                            # Debug logging for content addition
                            content_count = len(self.current_session.presentation_content)
                            logger.info(f"Added content #{content_count}: {analysis.content_type.value} - "
                                      f"{analysis.description[:50]}...")

                            # Notify callback if available
                            if self.on_content_update:
                                # Schedule callback in main event loop
                                asyncio.run_coroutine_threadsafe(
                                    self._call_callback(self.on_content_update, {
                                        "content_type": analysis.content_type.value,
                                        "text": analysis.extracted_text,
                                        "key_elements": analysis.key_elements,
                                        "description": analysis.description
                                    }),
                                    asyncio.get_event_loop()
                                )

                            # If we have enough content, trigger question generation
                            if content_count >= 2 and content_count % 2 == 0:
                                logger.info("Sufficient content detected, triggering question generation")
                                # This will be handled by the main interview flow

                else:
                    logger.warning("Empty OCR result - content detection may be failing")

            except Exception as e:
                logger.error(f"Content processing error: {e}")
                logger.error(f"Error type: {type(e).__name__}")
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")

        # Add callback to screen capture
        self.screen_capture.add_callback(process_frame_sync)
        self.screen_capture.start_capture()

        # Keep collecting until stopped
        while self.is_running:
            await asyncio.sleep(1)

        self.screen_capture.stop_capture()

    async def _run_interview_flow(self):
        """Main interview flow logic"""
        if not self.current_session:
            return

        logger.info("Starting interview flow")

        # Wait for initial content to be collected
        await asyncio.sleep(5)

        question_count = 0
        last_question_time = datetime.now()

        while self.is_running and question_count < self.max_questions:
            current_time = datetime.now()

            # Check if enough time has passed since last question
            if (current_time - last_question_time).total_seconds() < self.question_interval:
                await asyncio.sleep(5)
                continue

            # Check if we have enough content to generate questions
            content_count = len(self.current_session.presentation_content)
            if content_count < 2:
                logger.info(f"Waiting for more content (have {content_count}, need 2)")
                await asyncio.sleep(5)
                continue

            # Debug logging for interview flow
            logger.info(f"Proceeding with question generation. Content count: {content_count}, "
                       f"Questions asked: {question_count}")

            try:
                # Generate question based on recent content
                question = await self._generate_next_question()

                if question:
                    # Ask the question
                    await self._ask_question(question)
                    question_count += 1
                    last_question_time = current_time

                    # Wait for and process response
                    await self._wait_for_response(question)

                    # Generate follow-up if needed
                    if question_count < self.max_questions - 1:
                        follow_up = await self._generate_follow_up_question(question)
                        if follow_up:
                            await self._ask_question(follow_up)
                            question_count += 1
                            await self._wait_for_response(follow_up)

                # Wait before next question cycle
                await asyncio.sleep(self.question_interval)

            except Exception as e:
                logger.error(f"Interview flow error: {e}")
                await asyncio.sleep(10)  # Wait longer on error

        # Complete interview
        await self._complete_interview()

    async def _generate_next_question(self) -> Optional[Any]:
        """Generate the next appropriate question"""
        if not self.current_session or not self.question_generator:
            return None

        # Get recent content
        recent_content = self.current_session.presentation_content[-5:]  # Last 5 content items

        if not recent_content:
            return None

        # Combine content for context
        content_text = " ".join([c.text_content for c in recent_content])
        content_types = list(set([c.content_type for c in recent_content]))

        context_info = {
            "key_elements": [elem for c in recent_content for elem in c.key_elements],
            "project_type": self._infer_project_type(content_types),
            "previous_responses": []  # Could be populated from session
        }

        # Generate questions
        questions = await self.question_generator.generate_questions(
            content_text=content_text,
            content_type=content_types[0] if content_types else "unknown",
            context_info=context_info,
            num_questions=1
        )

        return questions[0] if questions else None

    async def _generate_follow_up_question(self, previous_question: Any) -> Optional[Any]:
        """Generate a follow-up question"""
        if not self.question_generator or not previous_question:
            return None

        # Get the last response
        if hasattr(previous_question, 'response') and previous_question.response:
            context_info = {
                "previous_responses": [previous_question.response]
            }

            questions = await self.question_generator._generate_follow_up_questions(
                context="Follow-up based on previous response",
                previous_responses=[previous_question.response],
                num_questions=1
            )

            return questions[0] if questions else None

        return None

    async def _ask_question(self, question: Any):
        """Ask a question and update session"""
        if not self.current_session:
            return

        from .session import InterviewQuestion

        interview_question = InterviewQuestion(
            id=str(uuid.uuid4()),
            question_text=question.question,
            question_type=question.question_type.value,
            asked_at=datetime.now()
        )

        self.current_session.add_question(interview_question)
        self.current_session.current_state = InterviewState.QUESTIONING

        # Convert question to speech and play it
        if self.text_to_speech:
            try:
                logger.info("Speaking question...")
                await self.text_to_speech.speak(question.question)
                logger.info("Question spoken successfully")
            except Exception as e:
                logger.error(f"TTS error: {e}. Question will be text-only.")

        # Notify callback
        if self.on_question_asked:
            logger.info(f"Triggering question callback for: {question.question[:30]}...")
            await self._call_callback(self.on_question_asked, question.question)
        else:
            logger.warning("No question callback set - questions won't be sent to frontend!")

        logger.info(f"Asked question: {question.question[:50]}...")

    async def _wait_for_response(self, question: Any):
        """Wait for and process a response to a question"""
        if not self.current_session or not self.speech_capture:
            return

        self.current_session.current_state = InterviewState.ANSWERING

        # Start recording
        self.speech_capture.start_recording()

        # Wait for speech or timeout
        speech_detected = await self.speech_capture.wait_for_speech(timeout=self.response_timeout)

        if speech_detected:
            # Record for a few more seconds to capture the full response
            await asyncio.sleep(3)
        else:
            # Timeout - still get whatever was captured
            logger.warning("No speech detected within timeout")

        # Stop recording and get audio
        audio_data = self.speech_capture.stop_recording()

        if audio_data:
            # Transcribe the response
            transcription = await self.speech_transcription.transcribe(audio_data)

            if transcription.get("text"):
                # Update the question with response
                if self.current_session.questions:
                    last_question = self.current_session.questions[-1]
                    self.current_session.update_question_response(
                        last_question.id,
                        transcription["text"]
                    )

                    # Notify transcription callback
                    if self.on_transcription_update:
                        await self._call_callback(self.on_transcription_update, transcription["text"])

                    # Evaluate the response
                    evaluation = await self.question_generator.evaluate_response(
                        question, transcription["text"]
                    )

                    self.current_session.update_question_evaluation(
                        last_question.id, evaluation
                    )

                    logger.info(f"Response recorded and evaluated for question {last_question.id}")

        self.current_session.current_state = InterviewState.EVALUATING

    async def _complete_interview(self):
        """Complete the interview and generate final report"""
        if not self.current_session:
            return

        logger.info("Completing interview")

        self.current_session.complete_session()
        report = self.current_session.generate_feedback_report()

        # Could save report to file or database here
        logger.info(f"Interview completed. Final score: {report['scores']['overall']}")

        self.current_session = None

    def _infer_project_type(self, content_types: List[str]) -> str:
        """Infer project type from content types"""
        if "code" in content_types:
            return "software_development"
        elif "diagram" in content_types:
            return "system_design"
        elif "slides" in content_types:
            return "presentation"
        else:
            return "general_technical"

    async def _call_callback(self, callback: Callable, *args):
        """Safely call a callback function"""
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(*args)
            else:
                callback(*args)
        except Exception as e:
            logger.error(f"Callback error: {e}")

    # Public interface methods
    def set_question_callback(self, callback: Callable[[str], None]):
        """Set callback for when questions are asked"""
        self.on_question_asked = callback

    def set_content_callback(self, callback: Callable[[Dict[str, Any]], None]):
        """Set callback for content updates"""
        self.on_content_update = callback

    def set_transcription_callback(self, callback: Callable[[str], None]):
        """Set callback for transcription updates"""
        self.on_transcription_update = callback

    def get_current_session(self) -> Optional[InterviewSession]:
        """Get the current active session"""
        return self.current_session

    def get_session_report(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get the final report for a completed session"""
        session = self.interview_manager.get_session(session_id)
        return session.generate_feedback_report() if session else None
