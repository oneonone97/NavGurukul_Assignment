"""
AI-powered question generation using OpenAI API
"""

import openai
import json
from typing import Dict, List, Optional, Any
import logging
import asyncio
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class QuestionType(Enum):
    TECHNICAL_DEPTH = "technical_depth"
    CLARITY = "clarity"
    ORIGINALITY = "originality"
    IMPLEMENTATION = "implementation"
    FOLLOW_UP = "follow_up"
    CONCEPTUAL = "conceptual"


@dataclass
class GeneratedQuestion:
    """Represents a generated question"""
    question: str
    question_type: QuestionType
    context: str
    difficulty_level: str  # "beginner", "intermediate", "advanced"
    expected_keywords: List[str]
    rationale: str


class QuestionGenerator:
    """Generates context-aware questions using OpenAI"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4"):
        self.api_key = api_key or openai.api_key
        self.model = model
        self.client = openai.AsyncOpenAI(api_key=self.api_key) if self.api_key else None

        # Question templates for different types
        self.question_templates = {
            QuestionType.TECHNICAL_DEPTH: """
            Generate a technical question that tests deep understanding of the implementation details.
            Focus on: algorithms, data structures, performance considerations, edge cases, or system design.
            """,
            QuestionType.CLARITY: """
            Generate a question that tests how clearly the presenter can explain complex concepts.
            Focus on: simplifying technical jargon, analogies, or breaking down complex ideas.
            """,
            QuestionType.ORIGINALITY: """
            Generate a question that explores creative or innovative aspects of the project.
            Focus on: unique approaches, novel solutions, or creative problem-solving.
            """,
            QuestionType.IMPLEMENTATION: """
            Generate a question about practical implementation details and challenges.
            Focus on: coding decisions, debugging, deployment, or real-world considerations.
            """,
            QuestionType.CONCEPTUAL: """
            Generate a question that tests fundamental understanding of the concepts.
            Focus on: theoretical foundations, principles, or broader applications.
            """
        }

    async def generate_questions(self,
                               content_text: str,
                               content_type: str,
                               context_info: Dict[str, Any],
                               num_questions: int = 3,
                               difficulty: str = "intermediate") -> List[GeneratedQuestion]:
        """Generate questions based on presentation content"""

        if not self.client:
            logger.error("OpenAI client not initialized")
            return []

        try:
            # Prepare context for AI
            context = self._prepare_context(content_text, content_type, context_info)

            # Generate questions for different types
            questions = []

            # Mix of question types
            question_types = [
                QuestionType.TECHNICAL_DEPTH,
                QuestionType.CLARITY,
                QuestionType.ORIGINALITY,
                QuestionType.IMPLEMENTATION,
                QuestionType.CONCEPTUAL
            ]

            for q_type in question_types[:num_questions]:
                question = await self._generate_single_question(
                    context, q_type, difficulty
                )
                if question:
                    questions.append(question)

            # Add follow-up questions if we have response context
            if context_info.get("previous_responses"):
                follow_ups = await self._generate_follow_up_questions(
                    context, context_info["previous_responses"], 2
                )
                questions.extend(follow_ups)

            return questions

        except Exception as e:
            logger.error(f"Question generation error: {e}")
            return []

    def _prepare_context(self, content_text: str, content_type: str, context_info: Dict) -> str:
        """Prepare context information for the AI"""
        context_parts = []

        # Basic content
        context_parts.append(f"Content Type: {content_type}")
        context_parts.append(f"Content Text: {content_text[:1000]}...")  # Limit length

        # Add key elements if available
        if "key_elements" in context_info:
            context_parts.append(f"Key Elements: {', '.join(context_info['key_elements'])}")

        # Add previous responses for context
        if "previous_responses" in context_info:
            responses = context_info["previous_responses"][-3:]  # Last 3 responses
            context_parts.append(f"Previous Responses: {'; '.join(responses)}")

        # Add project type hints
        if "project_type" in context_info:
            context_parts.append(f"Project Type: {context_info['project_type']}")

        return "\n".join(context_parts)

    async def _generate_single_question(self,
                                      context: str,
                                      question_type: QuestionType,
                                      difficulty: str) -> Optional[GeneratedQuestion]:
        """Generate a single question of specified type"""

        template = self.question_templates.get(question_type, "")

        prompt = f"""
        Based on the following presentation content, generate ONE thoughtful interview question.

        {template}

        Difficulty Level: {difficulty}

        Context:
        {context}

        Requirements:
        1. Question should be specific to the content presented
        2. Question should encourage detailed, thoughtful responses
        3. Include 2-3 keywords that a good answer should contain
        4. Provide a brief rationale for why this question tests the intended skill

        Format your response as JSON:
        {{
            "question": "The question text",
            "expected_keywords": ["keyword1", "keyword2", "keyword3"],
            "rationale": "Why this question is effective"
        }}
        """

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert technical interviewer. Generate thoughtful, specific questions based on presentation content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.7
            )

            result_text = response.choices[0].message.content.strip()

            # Parse JSON response
            try:
                result_data = json.loads(result_text)
            except json.JSONDecodeError:
                # Fallback: extract question from text
                logger.warning("Failed to parse JSON response, using fallback")
                return None

            return GeneratedQuestion(
                question=result_data["question"],
                question_type=question_type,
                context=context[:200],  # Truncate for storage
                difficulty_level=difficulty,
                expected_keywords=result_data.get("expected_keywords", []),
                rationale=result_data.get("rationale", "")
            )

        except Exception as e:
            logger.error(f"Single question generation error: {e}")
            return None

    async def _generate_follow_up_questions(self,
                                          context: str,
                                          previous_responses: List[str],
                                          num_questions: int) -> List[GeneratedQuestion]:
        """Generate follow-up questions based on previous responses"""

        if not previous_responses:
            return []

        responses_text = "\n".join(f"Response {i+1}: {resp}" for i, resp in enumerate(previous_responses))

        prompt = f"""
        Based on the presentation content and previous responses, generate {num_questions} follow-up questions.

        Context:
        {context}

        Previous Responses:
        {responses_text}

        Requirements:
        - Questions should build on previous answers
        - Questions should probe deeper into areas of uncertainty or incomplete explanations
        - Questions should test understanding of implications or applications

        Format as JSON array of objects with the same structure as before.
        """

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert interviewer generating follow-up questions based on responses."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )

            result_text = response.choices[0].message.content.strip()

            try:
                questions_data = json.loads(result_text)
                if not isinstance(questions_data, list):
                    questions_data = [questions_data]
            except json.JSONDecodeError:
                logger.warning("Failed to parse follow-up questions JSON")
                return []

            questions = []
            for q_data in questions_data[:num_questions]:
                question = GeneratedQuestion(
                    question=q_data["question"],
                    question_type=QuestionType.FOLLOW_UP,
                    context=context[:200],
                    difficulty_level="intermediate",
                    expected_keywords=q_data.get("expected_keywords", []),
                    rationale=q_data.get("rationale", "")
                )
                questions.append(question)

            return questions

        except Exception as e:
            logger.error(f"Follow-up question generation error: {e}")
            return []

    async def evaluate_response(self,
                               question: GeneratedQuestion,
                               response: str) -> Dict[str, Any]:
        """Evaluate a response to a question"""

        prompt = f"""
        Evaluate the following response to an interview question.

        Question: {question.question}
        Response: {response}

        Expected Keywords: {', '.join(question.expected_keywords)}
        Question Type: {question.question_type.value}

        Evaluate on:
        1. Technical Accuracy (1-10)
        2. Completeness (1-10)
        3. Clarity (1-10)
        4. Relevance to question (1-10)

        Provide scores and brief feedback for each criterion.
        """

        try:
            response_eval = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert interviewer evaluating responses."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )

            evaluation_text = response_eval.choices[0].message.content

            # Parse evaluation (simplified)
            return {
                "evaluation_text": evaluation_text,
                "question_type": question.question_type.value,
                "response_length": len(response.split()),
                "contains_keywords": any(kw.lower() in response.lower() for kw in question.expected_keywords)
            }

        except Exception as e:
            logger.error(f"Response evaluation error: {e}")
            return {"error": str(e)}

    async def get_question_suggestions(self, topic: str, num_suggestions: int = 5) -> List[str]:
        """Get general question suggestions for a topic"""
        prompt = f"Generate {num_suggestions} thoughtful interview questions about {topic}."

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.7
            )

            questions_text = response.choices[0].message.content
            # Simple parsing - split by newlines and clean up
            questions = [q.strip().lstrip('123456789. ').strip('"') for q in questions_text.split('\n') if q.strip()]
            return questions[:num_suggestions]

        except Exception as e:
            logger.error(f"Question suggestions error: {e}")
            return []
