"""
Evaluation engine for scoring student performance
"""

import re
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class EvaluationCriteria(Enum):
    TECHNICAL_DEPTH = "technical_depth"
    CLARITY = "clarity"
    ORIGINALITY = "originality"
    IMPLEMENTATION = "implementation"


@dataclass
class EvaluationScore:
    """Represents a single evaluation score"""
    criteria: EvaluationCriteria
    score: float  # 1-10 scale
    max_score: float = 10.0
    feedback: str = ""
    keywords_found: List[str] = None
    strengths: List[str] = None
    weaknesses: List[str] = None

    def __post_init__(self):
        if self.keywords_found is None:
            self.keywords_found = []
        if self.strengths is None:
            self.strengths = []
        if self.weaknesses is None:
            self.weaknesses = []


@dataclass
class OverallEvaluation:
    """Complete evaluation results"""
    technical_depth: EvaluationScore
    clarity: EvaluationScore
    originality: EvaluationScore
    implementation: EvaluationScore
    overall_score: float
    grade: str  # A, B, C, D, F
    summary_feedback: str
    detailed_feedback: Dict[str, Any]


class EvaluationEngine:
    """Engine for evaluating student responses and overall performance"""

    def __init__(self):
        # Technical keywords and concepts for different domains
        self.technical_keywords = {
            "algorithms": ["algorithm", "complexity", "optimization", "efficiency", "time complexity", "space complexity"],
            "data_structures": ["array", "list", "dictionary", "hash table", "tree", "graph", "stack", "queue"],
            "programming": ["function", "class", "method", "variable", "loop", "conditional", "inheritance", "polymorphism"],
            "databases": ["sql", "nosql", "query", "index", "normalization", "transaction", "schema"],
            "web_development": ["http", "api", "rest", "frontend", "backend", "framework", "middleware"],
            "machine_learning": ["model", "training", "prediction", "accuracy", "dataset", "feature", "algorithm"],
            "system_design": ["scalability", "architecture", "microservices", "load balancing", "caching"]
        }

        # Clarity indicators
        self.clarity_indicators = [
            "for example", "specifically", "in other words", "to clarify",
            "let me explain", "basically", "essentially", "simply put"
        ]

        # Originality indicators
        self.originality_phrases = [
            "i came up with", "my approach", "i decided to", "i chose",
            "unique solution", "creative way", "innovative", "different approach"
        ]

    def evaluate_response(self,
                         question_text: str,
                         response_text: str,
                         question_type: str,
                         expected_keywords: List[str] = None) -> EvaluationScore:
        """Evaluate a single response"""

        if expected_keywords is None:
            expected_keywords = []

        # Determine which criteria to focus on based on question type
        primary_criteria = self._map_question_type_to_criteria(question_type)

        # Calculate score based on primary criteria
        if primary_criteria == EvaluationCriteria.TECHNICAL_DEPTH:
            score = self._evaluate_technical_depth(response_text, expected_keywords)
        elif primary_criteria == EvaluationCriteria.CLARITY:
            score = self._evaluate_clarity(response_text)
        elif primary_criteria == EvaluationCriteria.ORIGINALITY:
            score = self._evaluate_originality(response_text)
        elif primary_criteria == EvaluationCriteria.IMPLEMENTATION:
            score = self._evaluate_implementation(response_text, expected_keywords)
        else:
            score = self._calculate_general_score(response_text, expected_keywords)

        # Generate feedback
        feedback, strengths, weaknesses = self._generate_feedback(
            score, primary_criteria, response_text, expected_keywords
        )

        return EvaluationScore(
            criteria=primary_criteria,
            score=score,
            feedback=feedback,
            keywords_found=self._find_keywords(response_text, expected_keywords),
            strengths=strengths,
            weaknesses=weaknesses
        )

    def evaluate_overall_performance(self,
                                   evaluations: List[EvaluationScore],
                                   presentation_content: List[Any] = None) -> OverallEvaluation:
        """Evaluate overall student performance"""

        # Group evaluations by criteria
        criteria_scores = {}
        for eval_score in evaluations:
            if eval_score.criteria not in criteria_scores:
                criteria_scores[eval_score.criteria] = []
            criteria_scores[eval_score.criteria].append(eval_score.score)

        # Calculate average scores for each criteria
        tech_scores = criteria_scores.get(EvaluationCriteria.TECHNICAL_DEPTH, [])
        clarity_scores = criteria_scores.get(EvaluationCriteria.CLARITY, [])
        originality_scores = criteria_scores.get(EvaluationCriteria.ORIGINALITY, [])
        implementation_scores = criteria_scores.get(EvaluationCriteria.IMPLEMENTATION, [])

        technical_depth = EvaluationScore(
            criteria=EvaluationCriteria.TECHNICAL_DEPTH,
            score=sum(tech_scores) / len(tech_scores) if tech_scores else 5.0
        )

        clarity = EvaluationScore(
            criteria=EvaluationCriteria.CLARITY,
            score=sum(clarity_scores) / len(clarity_scores) if clarity_scores else 5.0
        )

        originality = EvaluationScore(
            criteria=EvaluationCriteria.ORIGINALITY,
            score=sum(originality_scores) / len(originality_scores) if originality_scores else 5.0
        )

        implementation = EvaluationScore(
            criteria=EvaluationCriteria.IMPLEMENTATION,
            score=sum(implementation_scores) / len(implementation_scores) if implementation_scores else 5.0
        )

        # Calculate overall score with weights
        weights = {
            EvaluationCriteria.TECHNICAL_DEPTH: 0.3,
            EvaluationCriteria.CLARITY: 0.25,
            EvaluationCriteria.ORIGINALITY: 0.25,
            EvaluationCriteria.IMPLEMENTATION: 0.2
        }

        overall_score = (
            technical_depth.score * weights[EvaluationCriteria.TECHNICAL_DEPTH] +
            clarity.score * weights[EvaluationCriteria.CLARITY] +
            originality.score * weights[EvaluationCriteria.ORIGINALITY] +
            implementation.score * weights[EvaluationCriteria.IMPLEMENTATION]
        )

        # Determine grade
        grade = self._calculate_grade(overall_score)

        # Generate feedback
        summary_feedback = self._generate_overall_feedback(
            technical_depth.score, clarity.score, originality.score, implementation.score
        )

        detailed_feedback = {
            "question_count": len(evaluations),
            "average_scores": {
                "technical_depth": technical_depth.score,
                "clarity": clarity.score,
                "originality": originality.score,
                "implementation": implementation.score
            },
            "strengths": self._identify_overall_strengths(
                technical_depth.score, clarity.score, originality.score, implementation.score
            ),
            "areas_for_improvement": self._identify_improvement_areas(
                technical_depth.score, clarity.score, originality.score, implementation.score
            ),
            "presentation_quality": self._evaluate_presentation_quality(presentation_content)
        }

        return OverallEvaluation(
            technical_depth=technical_depth,
            clarity=clarity,
            originality=originality,
            implementation=implementation,
            overall_score=overall_score,
            grade=grade,
            summary_feedback=summary_feedback,
            detailed_feedback=detailed_feedback
        )

    def _evaluate_technical_depth(self, response: str, expected_keywords: List[str]) -> float:
        """Evaluate technical depth of response"""
        score = 5.0  # Base score

        # Check for technical keywords
        found_keywords = self._find_keywords(response, expected_keywords)
        keyword_ratio = len(found_keywords) / max(len(expected_keywords), 1)
        score += keyword_ratio * 3  # Up to 3 points for keywords

        # Check for technical concepts across domains
        technical_concepts_found = 0
        for domain, keywords in self.technical_keywords.items():
            domain_keywords_found = sum(1 for kw in keywords if kw.lower() in response.lower())
            if domain_keywords_found > 0:
                technical_concepts_found += min(domain_keywords_found, 3)  # Cap per domain

        score += min(technical_concepts_found * 0.5, 2)  # Up to 2 points for technical concepts

        # Length and detail bonus
        word_count = len(response.split())
        if word_count > 50:
            score += 0.5  # Bonus for detailed responses

        return min(max(score, 1), 10)

    def _evaluate_clarity(self, response: str) -> float:
        """Evaluate clarity of explanation"""
        score = 5.0  # Base score

        # Check for clarity indicators
        clarity_count = sum(1 for indicator in self.clarity_indicators
                          if indicator.lower() in response.lower())
        score += min(clarity_count * 0.5, 2)  # Up to 2 points for clarity indicators

        # Sentence structure analysis
        sentences = re.split(r'[.!?]+', response)
        avg_sentence_length = sum(len(s.split()) for s in sentences) / max(len(sentences), 1)

        if 10 <= avg_sentence_length <= 25:  # Optimal sentence length
            score += 1
        elif avg_sentence_length > 35:  # Too complex sentences
            score -= 0.5

        # Check for jargon without explanation (penalty)
        technical_terms = ["algorithm", "polymorphism", "asynchronous", "scalability", "optimization"]
        unexplained_jargon = 0

        for term in technical_terms:
            if term in response.lower():
                # Look for explanation after the term
                term_index = response.lower().find(term)
                following_text = response[term_index + len(term):term_index + len(term) + 100]
                if not any(word in following_text.lower() for word in ["means", "is", "refers", "which"]):
                    unexplained_jargon += 1

        score -= min(unexplained_jargon * 0.5, 1.5)  # Penalty for unexplained jargon

        return min(max(score, 1), 10)

    def _evaluate_originality(self, response: str) -> float:
        """Evaluate originality and creativity"""
        score = 5.0  # Base score

        # Check for originality indicators
        originality_count = sum(1 for phrase in self.originality_phrases
                              if phrase.lower() in response.lower())
        score += min(originality_count * 0.8, 2.5)  # Up to 2.5 points for originality

        # Check for unique approaches or solutions
        unique_indicators = [
            "instead of", "rather than", "different from", "alternative",
            "i modified", "i adapted", "my solution", "my approach"
        ]

        unique_count = sum(1 for indicator in unique_indicators
                          if indicator.lower() in response.lower())
        score += min(unique_count * 0.5, 1.5)  # Up to 1.5 points for unique approaches

        # Check for problem-solving descriptions
        problem_solving_words = ["challenge", "problem", "issue", "solution", "overcame", "resolved"]
        problem_solving_count = sum(1 for word in problem_solving_words
                                  if word.lower() in response.lower())
        score += min(problem_solving_count * 0.3, 1)  # Up to 1 point for problem-solving

        return min(max(score, 1), 10)

    def _evaluate_implementation(self, response: str, expected_keywords: List[str]) -> float:
        """Evaluate understanding of implementation details"""
        score = 5.0  # Base score

        # Check for implementation-specific keywords
        implementation_keywords = [
            "code", "implementation", "deploy", "test", "debug", "maintain",
            "performance", "efficiency", "security", "integration", "api",
            "database", "frontend", "backend", "framework", "library"
        ]

        found_impl_keywords = sum(1 for kw in implementation_keywords
                                if kw.lower() in response.lower())
        score += min(found_impl_keywords * 0.4, 2)  # Up to 2 points for implementation keywords

        # Check for practical considerations
        practical_indicators = [
            "error handling", "edge case", "performance", "scalability",
            "testing", "deployment", "maintenance", "user experience"
        ]

        practical_count = sum(1 for indicator in practical_indicators
                            if indicator.lower() in response.lower())
        score += min(practical_count * 0.6, 2.5)  # Up to 2.5 points for practical considerations

        # Check for expected technical keywords
        found_expected = len(self._find_keywords(response, expected_keywords))
        expected_ratio = found_expected / max(len(expected_keywords), 1)
        score += expected_ratio * 0.5  # Up to 0.5 points for expected keywords

        return min(max(score, 1), 10)

    def _calculate_general_score(self, response: str, expected_keywords: List[str]) -> float:
        """Calculate a general score when criteria is unclear"""
        score = 5.0

        # Basic factors
        word_count = len(response.split())
        if word_count > 30:
            score += 1
        elif word_count < 10:
            score -= 1

        # Keyword matching
        found_keywords = len(self._find_keywords(response, expected_keywords))
        keyword_score = (found_keywords / max(len(expected_keywords), 1)) * 2
        score += keyword_score

        # Completeness check
        if any(word in response.lower() for word in ["because", "therefore", "however", "also"]):
            score += 0.5  # Shows logical thinking

        return min(max(score, 1), 10)

    def _find_keywords(self, text: str, keywords: List[str]) -> List[str]:
        """Find matching keywords in text"""
        found = []
        text_lower = text.lower()

        for keyword in keywords:
            if keyword.lower() in text_lower:
                found.append(keyword)

        return found

    def _map_question_type_to_criteria(self, question_type: str) -> EvaluationCriteria:
        """Map question type to evaluation criteria"""
        mapping = {
            "technical_depth": EvaluationCriteria.TECHNICAL_DEPTH,
            "clarity": EvaluationCriteria.CLARITY,
            "originality": EvaluationCriteria.ORIGINALITY,
            "implementation": EvaluationCriteria.IMPLEMENTATION,
            "conceptual": EvaluationCriteria.TECHNICAL_DEPTH,  # Default to technical
            "follow_up": EvaluationCriteria.CLARITY  # Follow-ups test clarity
        }

        return mapping.get(question_type, EvaluationCriteria.TECHNICAL_DEPTH)

    def _generate_feedback(self, score: float, criteria: EvaluationCriteria,
                          response: str, expected_keywords: List[str]) -> tuple:
        """Generate feedback for a score"""
        feedback = ""
        strengths = []
        weaknesses = []

        if criteria == EvaluationCriteria.TECHNICAL_DEPTH:
            if score >= 8:
                feedback = "Excellent technical depth with strong understanding of concepts."
                strengths.append("Deep technical knowledge demonstrated")
            elif score >= 6:
                feedback = "Good technical understanding with room for more detail."
                strengths.append("Solid grasp of technical concepts")
                weaknesses.append("Could provide more technical specifics")
            else:
                feedback = "Limited technical depth. Focus on understanding core concepts."
                weaknesses.append("Need to deepen technical understanding")

        elif criteria == EvaluationCriteria.CLARITY:
            if score >= 8:
                feedback = "Very clear and well-structured explanation."
                strengths.append("Excellent communication skills")
            elif score >= 6:
                feedback = "Generally clear with minor areas for improvement."
                strengths.append("Good explanation ability")
                weaknesses.append("Some concepts could be clearer")
            else:
                feedback = "Explanation needs significant improvement in clarity."
                weaknesses.append("Work on clearer explanations")

        elif criteria == EvaluationCriteria.ORIGINALITY:
            if score >= 8:
                feedback = "Highly original and creative approach."
                strengths.append("Creative problem-solving")
            elif score >= 6:
                feedback = "Shows some originality and creative thinking."
                strengths.append("Some innovative elements")
                weaknesses.append("Could be more creative")
            else:
                feedback = "Limited originality. Consider alternative approaches."
                weaknesses.append("Need more creative thinking")

        elif criteria == EvaluationCriteria.IMPLEMENTATION:
            if score >= 8:
                feedback = "Strong understanding of implementation details."
                strengths.append("Good practical knowledge")
            elif score >= 6:
                feedback = "Adequate implementation understanding."
                strengths.append("Basic implementation knowledge")
                weaknesses.append("Could address more practical details")
            else:
                feedback = "Weak implementation understanding."
                weaknesses.append("Focus on practical implementation aspects")

        return feedback, strengths, weaknesses

    def _calculate_grade(self, overall_score: float) -> str:
        """Convert numerical score to letter grade"""
        if overall_score >= 9.0:
            return "A"
        elif overall_score >= 8.0:
            return "B"
        elif overall_score >= 7.0:
            return "C"
        elif overall_score >= 6.0:
            return "D"
        else:
            return "F"

    def _generate_overall_feedback(self, tech: float, clarity: float,
                                 originality: float, implementation: float) -> str:
        """Generate overall feedback summary"""
        scores = [tech, clarity, originality, implementation]
        avg_score = sum(scores) / len(scores)

        if avg_score >= 8.0:
            feedback = "Outstanding performance across all evaluation criteria."
        elif avg_score >= 7.0:
            feedback = "Strong performance with consistent quality."
        elif avg_score >= 6.0:
            feedback = "Good performance with some areas for improvement."
        elif avg_score >= 5.0:
            feedback = "Satisfactory performance requiring development."
        else:
            feedback = "Performance needs significant improvement."

        return feedback

    def _identify_overall_strengths(self, tech: float, clarity: float,
                                  originality: float, implementation: float) -> List[str]:
        """Identify overall strengths"""
        strengths = []

        if tech >= 7.0:
            strengths.append("Strong technical foundation")
        if clarity >= 7.0:
            strengths.append("Clear communication skills")
        if originality >= 7.0:
            strengths.append("Creative and innovative thinking")
        if implementation >= 7.0:
            strengths.append("Practical implementation skills")

        return strengths

    def _identify_improvement_areas(self, tech: float, clarity: float,
                                  originality: float, implementation: float) -> List[str]:
        """Identify areas for improvement"""
        improvements = []

        if tech < 6.0:
            improvements.append("Strengthen technical knowledge and understanding")
        if clarity < 6.0:
            improvements.append("Improve communication and explanation clarity")
        if originality < 6.0:
            improvements.append("Develop more creative problem-solving approaches")
        if implementation < 6.0:
            improvements.append("Focus on practical implementation details")

        return improvements

    def _evaluate_presentation_quality(self, presentation_content: List[Any]) -> Dict[str, Any]:
        """Evaluate the quality of presentation content"""
        if not presentation_content:
            return {"score": 5.0, "feedback": "No presentation content captured"}

        # Analyze content diversity and quality
        content_types = [c.content_type for c in presentation_content]
        unique_types = set(content_types)

        type_diversity = len(unique_types) / 4.0  # Max 4 types: code, slides, diagram, ui

        # Content richness
        total_text_length = sum(len(c.text_content) for c in presentation_content)
        avg_content_length = total_text_length / len(presentation_content)

        # Quality score based on diversity and content amount
        quality_score = 5.0 + (type_diversity * 2) + min(avg_content_length / 200, 3)

        feedback = []
        if type_diversity > 0.5:
            feedback.append("Good variety of content types")
        if avg_content_length > 100:
            feedback.append("Substantial content presented")

        return {
            "score": min(quality_score, 10.0),
            "content_types": list(unique_types),
            "total_items": len(presentation_content),
            "feedback": feedback
        }
