"""
Interview session management
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import uuid
import logging
from enum import Enum

logger = logging.getLogger(__name__)


class InterviewState(Enum):
    WAITING = "waiting"
    PRESENTING = "presenting"
    QUESTIONING = "questioning"
    ANSWERING = "answering"
    EVALUATING = "evaluating"
    COMPLETED = "completed"
    PAUSED = "paused"


@dataclass
class InterviewQuestion:
    """Represents a question in the interview"""
    id: str
    question_text: str
    question_type: str
    asked_at: datetime
    answered_at: Optional[datetime] = None
    response: Optional[str] = None
    evaluation: Optional[Dict[str, Any]] = None
    follow_up_questions: List[str] = field(default_factory=list)


@dataclass
class PresentationContent:
    """Represents captured presentation content"""
    timestamp: datetime
    content_type: str
    text_content: str
    key_elements: List[str]
    confidence: float
    description: str


@dataclass
class InterviewSession:
    """Represents a complete interview session"""
    session_id: str
    student_name: str
    project_title: str
    start_time: datetime
    end_time: Optional[datetime] = None
    current_state: InterviewState = InterviewState.WAITING

    # Content tracking
    presentation_content: List[PresentationContent] = field(default_factory=list)
    questions: List[InterviewQuestion] = field(default_factory=list)

    # Evaluation scores
    technical_depth_score: float = 0.0
    clarity_score: float = 0.0
    originality_score: float = 0.0
    implementation_score: float = 0.0
    overall_score: float = 0.0

    # Metadata
    total_questions_asked: int = 0
    total_response_time: float = 0.0  # in seconds
    feedback_comments: List[str] = field(default_factory=list)

    def __post_init__(self):
        if not self.session_id:
            self.session_id = str(uuid.uuid4())

    def add_presentation_content(self, content: PresentationContent):
        """Add captured presentation content"""
        self.presentation_content.append(content)
        logger.info(f"Added presentation content: {content.content_type}")

    def add_question(self, question: InterviewQuestion):
        """Add a question to the session"""
        self.questions.append(question)
        self.total_questions_asked += 1
        logger.info(f"Added question: {question.question_text[:50]}...")

    def update_question_response(self, question_id: str, response: str):
        """Update a question with its response"""
        for question in self.questions:
            if question.id == question_id:
                question.response = response
                question.answered_at = datetime.now()
                response_time = (question.answered_at - question.asked_at).total_seconds()
                self.total_response_time += response_time
                logger.info(f"Updated response for question {question_id}")
                break

    def update_question_evaluation(self, question_id: str, evaluation: Dict[str, Any]):
        """Update a question with its evaluation"""
        for question in self.questions:
            if question.id == question_id:
                question.evaluation = evaluation
                logger.info(f"Updated evaluation for question {question_id}")
                break

    def calculate_final_scores(self):
        """Calculate final evaluation scores"""
        if not self.questions:
            return

        # Calculate average scores from question evaluations
        tech_scores = []
        clarity_scores = []
        originality_scores = []
        implementation_scores = []

        for question in self.questions:
            if question.evaluation:
                eval_data = question.evaluation

                # Extract scores from evaluation text or structured data
                if isinstance(eval_data, dict):
                    tech_scores.append(eval_data.get("technical_accuracy", 5))
                    clarity_scores.append(eval_data.get("clarity", 5))
                    originality_scores.append(eval_data.get("originality", 5))
                    implementation_scores.append(eval_data.get("implementation", 5))

        # Calculate averages
        if tech_scores:
            self.technical_depth_score = sum(tech_scores) / len(tech_scores)
        if clarity_scores:
            self.clarity_score = sum(clarity_scores) / len(clarity_scores)
        if originality_scores:
            self.originality_score = sum(originality_scores) / len(originality_scores)
        if implementation_scores:
            self.implementation_score = sum(implementation_scores) / len(implementation_scores)

        # Overall score is weighted average
        weights = [0.3, 0.25, 0.25, 0.2]  # technical, clarity, originality, implementation
        scores = [self.technical_depth_score, self.clarity_score,
                 self.originality_score, self.implementation_score]

        if all(s > 0 for s in scores):
            self.overall_score = sum(s * w for s, w in zip(scores, weights)) / sum(weights)
        else:
            self.overall_score = 5.0  # Default neutral score

        logger.info(f"Calculated final scores - Overall: {self.overall_score:.1f}")

    def generate_feedback_report(self) -> Dict[str, Any]:
        """Generate a comprehensive feedback report"""
        self.calculate_final_scores()

        report = {
            "session_id": self.session_id,
            "student_name": self.student_name,
            "project_title": self.project_title,
            "duration": (self.end_time - self.start_time).total_seconds() if self.end_time else 0,
            "total_questions": self.total_questions_asked,
            "average_response_time": self.total_response_time / max(self.total_questions_asked, 1),

            "scores": {
                "technical_depth": round(self.technical_depth_score, 1),
                "clarity": round(self.clarity_score, 1),
                "originality": round(self.originality_score, 1),
                "implementation": round(self.implementation_score, 1),
                "overall": round(self.overall_score, 1)
            },

            "strengths": self._identify_strengths(),
            "areas_for_improvement": self._identify_improvements(),
            "detailed_feedback": self._generate_detailed_feedback(),
            "question_summary": self._summarize_questions()
        }

        return report

    def _identify_strengths(self) -> List[str]:
        """Identify student strengths based on performance"""
        strengths = []

        if self.technical_depth_score >= 7:
            strengths.append("Strong technical understanding and depth of knowledge")
        if self.clarity_score >= 7:
            strengths.append("Excellent ability to explain concepts clearly")
        if self.originality_score >= 7:
            strengths.append("Creative and innovative approach to problem-solving")
        if self.implementation_score >= 7:
            strengths.append("Solid practical implementation skills")

        # Add content-based strengths
        if self.presentation_content:
            content_types = [c.content_type for c in self.presentation_content]
            if "code" in content_types:
                strengths.append("Good coding practices demonstrated")
            if "slides" in content_types:
                strengths.append("Well-structured presentation")

        return strengths[:5]  # Limit to 5 strengths

    def _identify_improvements(self) -> List[str]:
        """Identify areas for improvement"""
        improvements = []

        if self.technical_depth_score < 6:
            improvements.append("Focus on deepening technical understanding")
        if self.clarity_score < 6:
            improvements.append("Work on explaining concepts more clearly")
        if self.originality_score < 6:
            improvements.append("Explore more creative and innovative approaches")
        if self.implementation_score < 6:
            improvements.append("Strengthen practical implementation skills")

        # Check response times
        avg_response_time = self.total_response_time / max(self.total_questions_asked, 1)
        if avg_response_time > 120:  # More than 2 minutes per question
            improvements.append("Consider preparing more structured responses")

        return improvements[:5]

    def _generate_detailed_feedback(self) -> str:
        """Generate detailed feedback text"""
        feedback_parts = []

        feedback_parts.append(f"Overall Performance: {self.overall_score:.1f}/10")

        if self.questions:
            answered_questions = sum(1 for q in self.questions if q.response)
            feedback_parts.append(f"Questions Answered: {answered_questions}/{len(self.questions)}")

        if self.presentation_content:
            content_types = list(set(c.content_type for c in self.presentation_content))
            feedback_parts.append(f"Content Types Covered: {', '.join(content_types)}")

        return ". ".join(feedback_parts)

    def _summarize_questions(self) -> List[Dict[str, Any]]:
        """Summarize all questions and responses"""
        summary = []

        for question in self.questions:
            q_summary = {
                "question": question.question_text,
                "type": question.question_type,
                "response_length": len(question.response.split()) if question.response else 0,
                "has_evaluation": question.evaluation is not None
            }

            if question.answered_at and question.asked_at:
                q_summary["response_time"] = (question.answered_at - question.asked_at).total_seconds()

            summary.append(q_summary)

        return summary

    def complete_session(self):
        """Mark the session as completed"""
        self.end_time = datetime.now()
        self.current_state = InterviewState.COMPLETED
        self.calculate_final_scores()
        logger.info(f"Session {self.session_id} completed")

    def pause_session(self):
        """Pause the current session"""
        self.current_state = InterviewState.PAUSED
        logger.info(f"Session {self.session_id} paused")

    def resume_session(self):
        """Resume a paused session"""
        if self.current_state == InterviewState.PAUSED:
            self.current_state = InterviewState.PRESENTING
            logger.info(f"Session {self.session_id} resumed")


class InterviewManager:
    """Manages multiple interview sessions"""

    def __init__(self):
        self.active_sessions: Dict[str, InterviewSession] = {}
        self.completed_sessions: List[InterviewSession] = []

    def create_session(self, student_name: str, project_title: str) -> InterviewSession:
        """Create a new interview session"""
        session = InterviewSession(
            session_id="",
            student_name=student_name,
            project_title=project_title,
            start_time=datetime.now(),
            current_state=InterviewState.WAITING
        )

        self.active_sessions[session.session_id] = session
        logger.info(f"Created session {session.session_id} for {student_name}")
        return session

    def get_session(self, session_id: str) -> Optional[InterviewSession]:
        """Get a session by ID"""
        return self.active_sessions.get(session_id)

    def end_session(self, session_id: str):
        """End an active session"""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            session.complete_session()
            self.completed_sessions.append(session)
            del self.active_sessions[session_id]
            logger.info(f"Ended session {session_id}")

    def get_all_sessions(self) -> List[InterviewSession]:
        """Get all sessions (active and completed)"""
        return list(self.active_sessions.values()) + self.completed_sessions

    def get_active_sessions(self) -> List[InterviewSession]:
        """Get only active sessions"""
        return list(self.active_sessions.values())
