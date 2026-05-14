"""
Progress tracking tool handlers for MCP server.

This module implements tools for tracking and retrieving learner progress.
These tools enable AI assistants to monitor learning activities and
provide personalized progress updates.
"""

import logging
from datetime import datetime
from typing import Any, Dict, Optional

import httpx

from mcp_server.server import ToolParameter
from mcp_server.tools.base import ToolContext, ToolHandler, APIError

log = logging.getLogger(__name__)


class GetLearnerProgressHandler(ToolHandler):
    """Handler for retrieving learner progress through courses."""

    @property
    def tool_name(self) -> str:
        return "get_learner_progress"

    @property
    def tool_description(self) -> str:
        return (
            "Retrieves a learner's progress through a specific course. "
            "Returns detailed progress including completed modules, current position, "
            "time spent, quiz scores, and achievement badges. Use this to provide "
            "learners with progress updates or celebrate their achievements."
        )

    @property
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        return {
            "learner_id": ToolParameter(
                name="learner_id",
                description="The unique identifier of the learner",
                type="string",
                required=True,
            ),
            "course_id": ToolParameter(
                name="course_id",
                description="The unique identifier of the course",
                type="string",
                required=True,
            ),
            "include_details": ToolParameter(
                name="include_details",
                description="Whether to include detailed activity breakdown",
                type="boolean",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Retrieve learner progress for a course."""
        learner_id = parameters.get("learner_id")
        course_id = parameters.get("course_id")
        include_details = parameters.get("include_details", False)

        if not learner_id:
            raise ValueError("learner_id is required")
        if not course_id:
            raise ValueError("course_id is required")

        try:
            async with httpx.AsyncClient() as client:
                url = f"{context.api_base_url}/learners/{learner_id}/progress"
                params = {"course_id": course_id}
                if include_details:
                    params["include_details"] = "true"

                response = await client.get(
                    url,
                    params=params,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=30.0,
                )

                if response.status_code == 404:
                    return {
                        "success": False,
                        "error": "Progress not found",
                        "learner_id": learner_id,
                        "course_id": course_id,
                    }

                if response.status_code != 200:
                    raise APIError(
                        f"Failed to retrieve progress: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "learner_id": learner_id,
                    "course_id": course_id,
                    "progress": {
                        "completion_percentage": data.get("completion_percentage", 0),
                        "completed_modules": data.get("completed_modules", []),
                        "current_module": data.get("current_module"),
                        "current_topic": data.get("current_topic"),
                        "total_time_seconds": data.get("total_time_seconds", 0),
                        "last_activity": data.get("last_activity"),
                        "quiz_scores": data.get("quiz_scores", []),
                        "achievements": data.get("achievements", []),
                        "streak_days": data.get("streak_days", 0),
                    },
                }
        except APIError:
            raise
        except Exception as e:
            log.error(
                "Error retrieving learner progress",
                error=str(e),
                learner_id=learner_id,
                course_id=course_id,
            )
            raise APIError(f"Failed to retrieve progress: {str(e)}")


class RecordLessonCompleteHandler(ToolHandler):
    """Handler for recording lesson completion."""

    @property
    def tool_name(self) -> str:
        return "record_lesson_complete"

    @property
    def tool_description(self) -> str:
        return (
            "Records the completion of a lesson or module by a learner. "
            "Updates progress, awards XP, and may trigger achievements. "
            "Use this after a learner finishes a lesson, reading, or activity."
        )

    @property
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        return {
            "learner_id": ToolParameter(
                name="learner_id",
                description="The unique identifier of the learner",
                type="string",
                required=True,
            ),
            "lesson_id": ToolParameter(
                name="lesson_id",
                description="The unique identifier of the completed lesson",
                type="string",
                required=True,
            ),
            "course_id": ToolParameter(
                name="course_id",
                description="The unique identifier of the course",
                type="string",
                required=True,
            ),
            "time_spent_seconds": ToolParameter(
                name="time_spent_seconds",
                description="Time spent on the lesson in seconds",
                type="integer",
                required=False,
            ),
            "score": ToolParameter(
                name="score",
                description="Score for graded assessments (0-100)",
                type="number",
                required=False,
            ),
            "notes": ToolParameter(
                name="notes",
                description="Optional learner reflections or notes",
                type="string",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Record a lesson completion."""
        learner_id = parameters.get("learner_id")
        lesson_id = parameters.get("lesson_id")
        course_id = parameters.get("course_id")
        time_spent_seconds = parameters.get("time_spent_seconds")
        score = parameters.get("score")
        notes = parameters.get("notes")

        if not learner_id:
            raise ValueError("learner_id is required")
        if not lesson_id:
            raise ValueError("lesson_id is required")
        if not course_id:
            raise ValueError("course_id is required")

        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "lesson_id": lesson_id,
                    "course_id": course_id,
                }
                if time_spent_seconds is not None:
                    payload["time_spent_seconds"] = time_spent_seconds
                if score is not None:
                    payload["score"] = score
                if notes:
                    payload["notes"] = notes

                response = await client.post(
                    f"{context.api_base_url}/learners/{learner_id}/completions",
                    json=payload,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=30.0,
                )

                if response.status_code == 404:
                    return {
                        "success": False,
                        "error": "Lesson or learner not found",
                    }

                if response.status_code != 200:
                    raise APIError(
                        f"Failed to record completion: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "learner_id": learner_id,
                    "lesson_id": lesson_id,
                    "course_id": course_id,
                    "completion": {
                        "recorded_at": data.get("recorded_at"),
                        "new_completion_percentage": data.get("new_completion_percentage"),
                        "xp_earned": data.get("xp_earned", 0),
                        "level_up": data.get("level_up", False),
                        "new_level": data.get("new_level"),
                        "achievements_earned": data.get("achievements_earned", []),
                        "streak_updated": data.get("streak_updated", False),
                    },
                }
        except APIError:
            raise
        except Exception as e:
            log.error(
                "Error recording lesson completion",
                error=str(e),
                learner_id=learner_id,
                lesson_id=lesson_id,
            )
            raise APIError(f"Failed to record completion: {str(e)}")


class GetLeaderboardHandler(ToolHandler):
    """Handler for retrieving course leaderboard."""

    @property
    def tool_name(self) -> str:
        return "get_leaderboard"

    @property
    def tool_description(self) -> str:
        return (
            "Retrieves the course leaderboard for competitive learners. "
            "Returns a ranked list of learners with their progress percentages "
            "and points. Use this to foster healthy competition and motivation."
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
            "time_range": ToolParameter(
                name="time_range",
                description="Time range for leaderboard: 'daily', 'weekly', or 'all_time'",
                type="string",
                required=False,
                enum_values=["daily", "weekly", "all_time"],
            ),
            "limit": ToolParameter(
                name="limit",
                description="Maximum number of entries to return (default 10)",
                type="integer",
                required=False,
            ),
            "learner_id": ToolParameter(
                name="learner_id",
                description="Optional learner ID to include their rank in response",
                type="string",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Retrieve the course leaderboard."""
        course_id = parameters.get("course_id")
        time_range = parameters.get("time_range", "all_time")
        limit = parameters.get("limit", 10)
        learner_id = parameters.get("learner_id")

        if not course_id:
            raise ValueError("course_id is required")

        try:
            async with httpx.AsyncClient() as client:
                url = f"{context.api_base_url}/courses/{course_id}/leaderboard"
                params = {
                    "time_range": time_range,
                    "limit": limit,
                }
                if learner_id:
                    params["learner_id"] = learner_id

                response = await client.get(
                    url,
                    params=params,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=30.0,
                )

                if response.status_code == 404:
                    return {
                        "success": False,
                        "error": "Course not found",
                        "course_id": course_id,
                    }

                if response.status_code != 200:
                    raise APIError(
                        f"Failed to retrieve leaderboard: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "course_id": course_id,
                    "time_range": time_range,
                    "entries": data.get("entries", []),
                    "total_participants": data.get("total_participants", 0),
                    "learner_rank": data.get("learner_rank"),
                    "updated_at": data.get("updated_at"),
                }
        except APIError:
            raise
        except Exception as e:
            log.error(
                "Error retrieving leaderboard",
                error=str(e),
                course_id=course_id,
            )
            raise APIError(f"Failed to retrieve leaderboard: {str(e)}")
