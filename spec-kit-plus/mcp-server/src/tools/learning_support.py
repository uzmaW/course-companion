"""
Learning support tool handlers for MCP server.

This module implements tools for providing learning support including
concept explanations, Socratic guidance, and achievement tracking.
These tools enable AI assistants to help learners understand concepts
and stay motivated.
"""

import logging
from typing import Any, Dict, List, Optional

import httpx

from mcp_server.server import ToolParameter
from mcp_server.tools.base import ToolContext, ToolHandler, APIError

log = logging.getLogger(__name__)


class ExplainConceptHandler(ToolHandler):
    """Handler for explaining concepts to learners."""

    @property
    def tool_name(self) -> str:
        return "explain_concept"

    @property
    def tool_description(self) -> str:
        return (
            "Generates an explanation of a concept at the learner's level. "
            "Provides personalized explanations with examples, analogies, and "
            "progressive complexity. Use this when learners ask for explanations "
            "or need clarification on concepts."
        )

    @property
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        return {
            "concept": ToolParameter(
                name="concept",
                description="The concept to explain",
                type="string",
                required=True,
            ),
            "learner_id": ToolParameter(
                name="learner_id",
                description="Optional learner ID for personalization",
                type="string",
                required=False,
            ),
            "depth": ToolParameter(
                name="depth",
                description="Explanation depth: 'basic', 'intermediate', or 'advanced'",
                type="string",
                required=False,
                enum_values=["basic", "intermediate", "advanced"],
            ),
            "format": ToolParameter(
                name="format",
                description="Format of explanation: 'text', 'examples', 'analogy', or 'all'",
                type="string",
                required=False,
                enum_values=["text", "examples", "analogy", "all"],
            ),
            "course_id": ToolParameter(
                name="course_id",
                description="Optional course ID to ground explanation in course content",
                type="string",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Generate a concept explanation."""
        concept = parameters.get("concept")
        learner_id = parameters.get("learner_id") or context.learner_id
        depth = parameters.get("depth", "intermediate")
        format_type = parameters.get("format", "all")
        course_id = parameters.get("course_id")

        if not concept:
            raise ValueError("concept is required")

        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "concept": concept,
                    "learner_id": learner_id,
                    "depth": depth,
                    "format": format_type,
                }
                if course_id:
                    payload["course_id"] = course_id

                response = await client.post(
                    f"{context.api_base_url}/concepts/explain",
                    json=payload,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=60.0,  # Explanations may take longer to generate
                )

                if response.status_code == 404:
                    return {
                        "success": False,
                        "error": "Concept not found in course materials",
                        "concept": concept,
                    }

                if response.status_code != 200:
                    raise APIError(
                        f"Failed to generate explanation: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "concept": concept,
                    "explanation": {
                        "summary": data.get("summary"),
                        "detailed_text": data.get("detailed_text"),
                        "examples": data.get("examples", []),
                        "analogies": data.get("analogies", []),
                        "prerequisites": data.get("prerequisites", []),
                        "related_concepts": data.get("related_concepts", []),
                        "depth_used": depth,
                    },
                    "context": {
                        "learner_id": learner_id,
                        "personalized": data.get("personalized", False),
                    },
                }
        except APIError:
            raise
        except Exception as e:
            log.error(
                "Error explaining concept",
                error=str(e),
                concept=concept,
            )
            raise APIError(f"Failed to generate explanation: {str(e)}")


class SocraticGuidanceHandler(ToolHandler):
    """Handler for providing Socratic-style guidance."""

    @property
    def tool_name(self) -> str:
        return "socratic_guidance"

    @property
    def tool_description(self) -> str:
        return (
            "Provides Socratic-style guidance for a problem without giving direct answers. "
            "Uses progressive hints to help learners discover solutions themselves. "
            "Supports multiple hint levels from subtle nudges to near-solutions. "
            "Use this to help learners who are stuck on problems."
        )

    @property
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        return {
            "problem_description": ToolParameter(
                name="problem_description",
                description="Description of the problem the learner is working on",
                type="string",
                required=True,
            ),
            "current_approach": ToolParameter(
                name="current_approach",
                description="What the learner has tried so far",
                type="string",
                required=False,
            ),
            "hint_level": ToolParameter(
                name="hint_level",
                description="Hint intensity 1-5 (1=subtle, 5=near-solution)",
                type="integer",
                required=False,
            ),
            "learner_id": ToolParameter(
                name="learner_id",
                description="Optional learner ID for personalized hints",
                type="string",
                required=False,
            ),
            "subject": ToolParameter(
                name="subject",
                description="Optional subject area for specialized guidance",
                type="string",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Provide Socratic guidance."""
        problem_description = parameters.get("problem_description")
        current_approach = parameters.get("current_approach")
        hint_level = parameters.get("hint_level", 3)
        learner_id = parameters.get("learner_id") or context.learner_id
        subject = parameters.get("subject")

        if not problem_description:
            raise ValueError("problem_description is required")

        # Validate hint level
        if not isinstance(hint_level, int) or hint_level < 1 or hint_level > 5:
            hint_level = 3

        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "problem_description": problem_description,
                    "hint_level": hint_level,
                    "learner_id": learner_id,
                }
                if current_approach:
                    payload["current_approach"] = current_approach
                if subject:
                    payload["subject"] = subject

                response = await client.post(
                    f"{context.api_base_url}/guidance/socratic",
                    json=payload,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=30.0,
                )

                if response.status_code != 200:
                    # Generate fallback guidance
                    return self._generate_fallback_guidance(
                        problem_description=problem_description,
                        current_approach=current_approach,
                        hint_level=hint_level,
                        learner_id=learner_id,
                    )

                data = response.json()
                return {
                    "success": True,
                    "guidance": {
                        "hint": data.get("hint"),
                        "probing_question": data.get("probing_question"),
                        "approach_suggestion": data.get("approach_suggestion"),
                        "hint_level": hint_level,
                        "next_hint_available": data.get("next_hint_available", True),
                    },
                    "metadata": {
                        "problem": problem_description,
                        "learner_id": learner_id,
                    },
                }
        except APIError:
            raise
        except Exception as e:
            log.error(
                "Error generating Socratic guidance",
                error=str(e),
            )
            return self._generate_fallback_guidance(
                problem_description=problem_description,
                current_approach=current_approach,
                hint_level=hint_level,
                learner_id=learner_id,
            )

    def _generate_fallback_guidance(
        self,
        problem_description: str,
        current_approach: Optional[str],
        hint_level: int,
        learner_id: str,
    ) -> Dict[str, Any]:
        """Generate fallback Socratic guidance when API is unavailable."""
        hint_templates = {
            1: [
                "What aspects of the problem have you considered so far?",
                "Can you break this down into smaller parts?",
                "What information do you have that might be useful?",
            ],
            2: [
                "Think about similar problems you've solved before.",
                "What would happen if you tried approaching this from a different angle?",
                "What constraints or conditions are important here?",
            ],
            3: [
                "Consider what the expected outcome should look like.",
                "Have you tried organizing the information you have?",
                "What steps might lead from what you know to what you need?",
            ],
            4: [
                "Let me give you a hint: think about [key concept].",
                "The solution involves [general approach].",
                "Consider how [concept A] relates to [concept B].",
            ],
            5: [
                "Here's a nearly-complete approach: [detailed steps].",
                "Try working through this example: [example].",
                "The answer follows this pattern: [pattern].",
            ],
        }

        hints = hint_templates.get(hint_level, hint_templates[3])

        return {
            "success": True,
            "guidance": {
                "hint": hints[hint_level % len(hints)],
                "probing_question": "What do you think might be a good next step?",
                "approach_suggestion": "Try working backwards from the desired outcome.",
                "hint_level": hint_level,
                "next_hint_available": hint_level < 5,
                "fallback": True,
            },
            "metadata": {
                "problem": problem_description,
                "learner_id": learner_id,
            },
        }


class GetAchievementsHandler(ToolHandler):
    """Handler for retrieving learner achievements."""

    @property
    def tool_name(self) -> str:
        return "get_achievements"

    @property
    def tool_description(self) -> str:
        return (
            "Retrieves learner achievements and badges. "
            "Returns earned achievements with descriptions, dates earned, "
            "and progress toward locked achievements. "
            "Use this to celebrate accomplishments and motivate learners."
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
                description="Optional course ID to filter achievements",
                type="string",
                required=False,
            ),
            "include_progress": ToolParameter(
                name="include_progress",
                description="Whether to include progress toward unearned achievements",
                type="boolean",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Retrieve learner achievements."""
        learner_id = parameters.get("learner_id")
        course_id = parameters.get("course_id")
        include_progress = parameters.get("include_progress", True)

        if not learner_id:
            raise ValueError("learner_id is required")

        try:
            async with httpx.AsyncClient() as client:
                url = f"{context.api_base_url}/learners/{learner_id}/achievements"
                params = {}
                if course_id:
                    params["course_id"] = course_id
                if include_progress:
                    params["include_progress"] = "true"

                response = await client.get(
                    url,
                    params=params,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=30.0,
                )

                if response.status_code == 404:
                    return {
                        "success": False,
                        "error": "Learner not found",
                    }

                if response.status_code != 200:
                    raise APIError(
                        f"Failed to retrieve achievements: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "learner_id": learner_id,
                    "achievements": {
                        "earned": data.get("earned", []),
                        "in_progress": data.get("in_progress", []) if include_progress else [],
                        "total_earned": data.get("total_earned", 0),
                        "total_points": data.get("total_points", 0),
                        "current_streak": data.get("current_streak", 0),
                        "longest_streak": data.get("longest_streak", 0),
                        "recently_unlocked": data.get("recently_unlocked", []),
                    },
                    "course_id": course_id,
                }
        except APIError:
            raise
        except Exception as e:
            log.error(
                "Error retrieving achievements",
                error=str(e),
                learner_id=learner_id,
            )
            raise APIError(f"Failed to retrieve achievements: {str(e)}")
