"""
Quiz and assessment tool handlers for MCP server.

This module implements tools for generating, submitting, and retrieving
quiz assessments. These tools enable AI assistants to create practice
questions and evaluate learner understanding.
"""

import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx

from mcp_server.server import ToolParameter
from mcp_server.tools.base import ToolContext, ToolHandler, APIError

log = logging.getLogger(__name__)


class GenerateQuizHandler(ToolHandler):
    """Handler for generating quizzes."""

    @property
    def tool_name(self) -> str:
        return "generate_quiz"

    @property
    def tool_description(self) -> str:
        return (
            "Creates a quiz for a specific topic or module. "
            "Generates questions with multiple choice, true/false, or short answer formats. "
            "Supports adaptive difficulty based on learner performance. "
            "Use this to create practice tests and knowledge checks."
        )

    @property
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        return {
            "course_id": ToolParameter(
                name="course_id",
                description="The unique identifier of the course",
                type="string",
                required=True,
            ),
            "topic_id": ToolParameter(
                name="topic_id",
                description="The topic to generate questions for",
                type="string",
                required=True,
            ),
            "num_questions": ToolParameter(
                name="num_questions",
                description="Number of questions to generate (default 5)",
                type="integer",
                required=False,
            ),
            "difficulty": ToolParameter(
                name="difficulty",
                description="Difficulty level: 'easy', 'medium', 'hard', or 'adaptive'",
                type="string",
                required=False,
                enum_values=["easy", "medium", "hard", "adaptive"],
            ),
            "question_types": ToolParameter(
                name="question_types",
                description="Types of questions to include as JSON array",
                type="array",
                required=False,
            ),
            "learner_id": ToolParameter(
                name="learner_id",
                description="Optional learner ID for adaptive difficulty",
                type="string",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Generate a new quiz."""
        course_id = parameters.get("course_id")
        topic_id = parameters.get("topic_id")
        num_questions = parameters.get("num_questions", 5)
        difficulty = parameters.get("difficulty", "adaptive")
        question_types = parameters.get("question_types")
        learner_id = parameters.get("learner_id") or context.learner_id

        if not course_id:
            raise ValueError("course_id is required")
        if not topic_id:
            raise ValueError("topic_id is required")

        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "course_id": course_id,
                    "topic_id": topic_id,
                    "num_questions": num_questions,
                    "difficulty": difficulty,
                }
                if question_types:
                    payload["question_types"] = question_types
                if learner_id:
                    payload["learner_id"] = learner_id

                response = await client.post(
                    f"{context.api_base_url}/quizzes/generate",
                    json=payload,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=60.0,  # Quiz generation may take longer
                )

                if response.status_code == 400:
                    return {
                        "success": False,
                        "error": "Invalid quiz generation parameters",
                    }

                if response.status_code != 200:
                    raise APIError(
                        f"Failed to generate quiz: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "quiz": {
                        "id": data.get("quiz_id"),
                        "course_id": course_id,
                        "topic_id": topic_id,
                        "title": data.get("title"),
                        "questions": data.get("questions", []),
                        "time_limit_minutes": data.get("time_limit_minutes"),
                        "passing_score": data.get("passing_score"),
                        "created_at": data.get("created_at"),
                    },
                    "metadata": {
                        "total_questions": data.get("total_questions", num_questions),
                        "difficulty": difficulty,
                    },
                }
        except APIError:
            raise
        except Exception as e:
            log.error(
                "Error generating quiz",
                error=str(e),
                course_id=course_id,
                topic_id=topic_id,
            )
            raise APIError(f"Failed to generate quiz: {str(e)}")


class SubmitQuizAnswerHandler(ToolHandler):
    """Handler for submitting quiz answers."""

    @property
    def tool_name(self) -> str:
        return "submit_quiz_answer"

    @property
    def tool_description(self) -> str:
        return (
            "Submits an answer to a quiz question and provides immediate feedback. "
            "Returns whether the answer is correct with explanations. "
            "Use this to let learners check their answers one at a time."
        )

    @property
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        return {
            "quiz_id": ToolParameter(
                name="quiz_id",
                description="The unique identifier of the quiz",
                type="string",
                required=True,
            ),
            "question_id": ToolParameter(
                name="question_id",
                description="The unique identifier of the question being answered",
                type="string",
                required=True,
            ),
            "answer": ToolParameter(
                name="answer",
                description="The learner's answer",
                type="string",
                required=True,
            ),
            "learner_id": ToolParameter(
                name="learner_id",
                description="The unique identifier of the learner",
                type="string",
                required=True,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Submit an answer to a quiz question."""
        quiz_id = parameters.get("quiz_id")
        question_id = parameters.get("question_id")
        answer = parameters.get("answer")
        learner_id = parameters.get("learner_id")

        if not quiz_id:
            raise ValueError("quiz_id is required")
        if not question_id:
            raise ValueError("question_id is required")
        if answer is None:
            raise ValueError("answer is required")
        if not learner_id:
            raise ValueError("learner_id is required")

        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "question_id": question_id,
                    "answer": answer,
                    "learner_id": learner_id,
                }

                response = await client.post(
                    f"{context.api_base_url}/quizzes/{quiz_id}/answers",
                    json=payload,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=30.0,
                )

                if response.status_code == 404:
                    return {
                        "success": False,
                        "error": "Quiz or question not found",
                    }

                if response.status_code == 400:
                    data = response.json()
                    return {
                        "success": False,
                        "error": data.get("error", "Invalid answer"),
                    }

                if response.status_code != 200:
                    raise APIError(
                        f"Failed to submit answer: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "quiz_id": quiz_id,
                    "question_id": question_id,
                    "result": {
                        "is_correct": data.get("is_correct"),
                        "correct_answer": data.get("correct_answer"),
                        "explanation": data.get("explanation"),
                        "points_earned": data.get("points_earned", 0),
                        "current_score": data.get("current_score"),
                        "questions_answered": data.get("questions_answered", 1),
                        "completed": data.get("completed", False),
                    },
                }
        except APIError:
            raise
        except Exception as e:
            log.error(
                "Error submitting quiz answer",
                error=str(e),
                quiz_id=quiz_id,
                question_id=question_id,
            )
            raise APIError(f"Failed to submit answer: {str(e)}")


class GetQuizResultsHandler(ToolHandler):
    """Handler for retrieving quiz results."""

    @property
    def tool_name(self) -> str:
        return "get_quiz_results"

    @property
    def tool_description(self) -> str:
        return (
            "Retrieves results for a completed quiz. "
            "Returns detailed results including all questions, learner answers, "
            "correct answers, score, and areas for improvement. "
            "Use this after a learner finishes a quiz to show their performance."
        )

    @property
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        return {
            "quiz_id": ToolParameter(
                name="quiz_id",
                description="The unique identifier of the quiz",
                type="string",
                required=True,
            ),
            "learner_id": ToolParameter(
                name="learner_id",
                description="The unique identifier of the learner",
                type="string",
                required=True,
            ),
            "include_answers": ToolParameter(
                name="include_answers",
                description="Whether to include correct answers in response",
                type="boolean",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Retrieve quiz results."""
        quiz_id = parameters.get("quiz_id")
        learner_id = parameters.get("learner_id")
        include_answers = parameters.get("include_answers", True)

        if not quiz_id:
            raise ValueError("quiz_id is required")
        if not learner_id:
            raise ValueError("learner_id is required")

        try:
            async with httpx.AsyncClient() as client:
                url = f"{context.api_base_url}/quizzes/{quiz_id}/results"
                params = {
                    "learner_id": learner_id,
                    "include_answers": str(include_answers).lower(),
                }

                response = await client.get(
                    url,
                    params=params,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=30.0,
                )

                if response.status_code == 404:
                    return {
                        "success": False,
                        "error": "Quiz results not found",
                    }

                if response.status_code != 200:
                    raise APIError(
                        f"Failed to retrieve quiz results: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "quiz_id": quiz_id,
                    "learner_id": learner_id,
                    "results": {
                        "score": data.get("score"),
                        "percentage": data.get("percentage"),
                        "passed": data.get("passed"),
                        "time_taken_seconds": data.get("time_taken_seconds"),
                        "completed_at": data.get("completed_at"),
                        "question_results": data.get("question_results", []),
                        "correct_count": data.get("correct_count"),
                        "total_questions": data.get("total_questions"),
                        "areas_of_strength": data.get("areas_of_strength", []),
                        "areas_for_improvement": data.get("areas_for_improvement", []),
                        "recommendations": data.get("recommendations", []),
                    },
                }
        except APIError:
            raise
        except Exception as e:
            log.error(
                "Error retrieving quiz results",
                error=str(e),
                quiz_id=quiz_id,
                learner_id=learner_id,
            )
            raise APIError(f"Failed to retrieve quiz results: {str(e)}")
