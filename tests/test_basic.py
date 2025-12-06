"""
Basic tests for AI Interviewer components
"""

import pytest
import asyncio
from unittest.mock import Mock, patch
from src.interview.session import InterviewSession, InterviewState
from src.interview.evaluation import EvaluationEngine, EvaluationCriteria


class TestInterviewSession:
    """Test interview session management"""

    def test_session_creation(self):
        """Test creating a new interview session"""
        session = InterviewSession(
            session_id="test-123",
            student_name="Test Student",
            project_title="Test Project",
            start_time=None
        )

        assert session.student_name == "Test Student"
        assert session.project_title == "Test Project"
        assert session.current_state == InterviewState.WAITING
        assert session.session_id == "test-123"

    def test_session_state_transitions(self):
        """Test session state changes"""
        session = InterviewSession(
            session_id="test-123",
            student_name="Test Student",
            project_title="Test Project",
            start_time=None
        )

        # Test state transitions
        session.current_state = InterviewState.PRESENTING
        assert session.current_state == InterviewState.PRESENTING

        session.current_state = InterviewState.QUESTIONING
        assert session.current_state == InterviewState.QUESTIONING

        session.complete_session()
        assert session.current_state == InterviewState.COMPLETED


class TestEvaluationEngine:
    """Test evaluation engine functionality"""

    def test_evaluation_creation(self):
        """Test creating evaluation scores"""
        from src.interview.evaluation import EvaluationScore

        score = EvaluationScore(
            criteria=EvaluationCriteria.TECHNICAL_DEPTH,
            score=8.5,
            feedback="Good technical understanding",
            strengths=["Clear explanations"],
            weaknesses=["Could be more detailed"]
        )

        assert score.criteria == EvaluationCriteria.TECHNICAL_DEPTH
        assert score.score == 8.5
        assert score.feedback == "Good technical understanding"
        assert "Clear explanations" in score.strengths

    def test_technical_depth_evaluation(self):
        """Test technical depth evaluation"""
        engine = EvaluationEngine()

        response = """
        I implemented a binary search algorithm with O(log n) time complexity.
        The algorithm uses a divide and conquer approach, recursively splitting
        the search space in half until the target element is found.
        """

        score = engine._evaluate_technical_depth(response, ["algorithm", "complexity", "binary search"])
        assert score >= 5.0  # Should get reasonable score

    def test_clarity_evaluation(self):
        """Test clarity evaluation"""
        engine = EvaluationEngine()

        clear_response = """
        For example, when we have a sorted array and need to find a specific element,
        we can use binary search. Basically, we compare the middle element with our target.
        If they're equal, we found it. If the target is smaller, we search the left half.
        """

        unclear_response = "Binary search is when you search by dividing the array log n times."

        clear_score = engine._evaluate_clarity(clear_response)
        unclear_score = engine._evaluate_clarity(unclear_response)

        assert clear_score > unclear_score  # Clear response should score higher

    def test_originality_evaluation(self):
        """Test originality evaluation"""
        engine = EvaluationEngine()

        original_response = """
        Instead of using a standard sorting algorithm, I came up with a hybrid approach
        that combines quicksort for large partitions and insertion sort for small ones.
        This unique solution performs better on partially sorted data.
        """

        standard_response = "I used the built-in sort function from the standard library."

        original_score = engine._evaluate_originality(original_response)
        standard_score = engine._evaluate_originality(standard_response)

        assert original_score > standard_score


class TestQuestionGeneration:
    """Test question generation (mocked)"""

    @pytest.mark.asyncio
    async def test_question_generation_mock(self):
        """Test question generation with mocked AI"""
        from src.ai.question_generator import QuestionGenerator, QuestionType

        generator = QuestionGenerator()

        # Mock the OpenAI client
        generator.client = Mock()

        # Mock the response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "question": "Can you explain your algorithm choice?",
            "expected_keywords": ["algorithm", "choice", "performance"],
            "rationale": "Tests understanding of design decisions"
        }
        '''
        generator.client.chat.completions.create = Mock(return_value=mock_response)

        questions = await generator.generate_questions(
            content_text="Algorithm implementation",
            content_type="code",
            context_info={},
            num_questions=1
        )

        assert len(questions) == 1
        assert questions[0].question == "Can you explain your algorithm choice?"
        assert questions[0].question_type == QuestionType.TECHNICAL_DEPTH


if __name__ == "__main__":
    # Run basic tests
    print("Running basic tests...")

    # Test session creation
    session_test = TestInterviewSession()
    session_test.test_session_creation()
    session_test.test_session_state_transitions()
    print("✅ Session tests passed")

    # Test evaluation
    eval_test = TestEvaluationEngine()
    eval_test.test_evaluation_creation()
    eval_test.test_technical_depth_evaluation()
    eval_test.test_clarity_evaluation()
    eval_test.test_originality_evaluation()
    print("✅ Evaluation tests passed")

    print("🎉 All basic tests passed!")
