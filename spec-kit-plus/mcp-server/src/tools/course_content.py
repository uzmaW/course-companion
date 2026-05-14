"""
Course content tool handlers for MCP server.

This module implements tools for retrieving and searching course content.
These tools enable AI assistants to access educational materials and
provide learners with relevant content.
"""

import logging
from typing import Any, Dict, Optional

import httpx

from mcp_server.context7_client import Context7Client
from mcp_server.server import ToolParameter
from mcp_server.tools.base import ToolContext, ToolHandler, APIError

log = logging.getLogger(__name__)


class GetCourseContentHandler(ToolHandler):
    """Handler for retrieving course content by ID or path."""

    @property
    def tool_name(self) -> str:
        return "get_course_content"

    @property
    def tool_description(self) -> str:
        return (
            "Retrieves course material for a specific topic or module. "
            "Returns structured content including objectives, key concepts, "
            "examples, and practice exercises. Use this when learners want "
            "to access or review course materials."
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
            "module_id": ToolParameter(
                name="module_id",
                description="Optional module identifier to fetch specific module content",
                type="string",
                required=False,
            ),
            "topic_id": ToolParameter(
                name="topic_id",
                description="Optional topic identifier to fetch specific topic content",
                type="string",
                required=False,
            ),
            "depth": ToolParameter(
                name="depth",
                description="Content depth level: 'brief', 'standard', or 'detailed'",
                type="string",
                required=False,
                enum_values=["brief", "standard", "detailed"],
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Retrieve course content based on the provided parameters."""
        course_id = parameters.get("course_id")
        module_id = parameters.get("module_id")
        topic_id = parameters.get("topic_id")
        depth = parameters.get("depth", "standard")

        if not course_id:
            raise ValueError("course_id is required")

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{context.api_base_url}/courses/{course_id}/content",
                    params={
                        "module_id": module_id,
                        "topic_id": topic_id,
                        "depth": depth,
                    },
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
                        f"Failed to retrieve course content: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "content": data.get("content", []),
                    "course_id": course_id,
                    "module_id": module_id,
                    "topic_id": topic_id,
                    "depth": depth,
                }
        except APIError:
            raise
        except Exception as e:
            log.error("Error retrieving course content", error=str(e), course_id=course_id)
            raise APIError(f"Failed to retrieve course content: {str(e)}")


class SearchCourseContentHandler(ToolHandler):
    """Handler for semantic search of course content using Context7."""

    def __init__(self):
        super().__init__()
        self.context7_client: Optional[Context7Client] = None

    def initialize(self, context7_client: Context7Client) -> None:
        """Initialize the handler with a Context7 client."""
        self.context7_client = context7_client

    @property
    def tool_name(self) -> str:
        return "search_course_content"

    @property
    def tool_description(self) -> str:
        return (
            "Searches course materials using semantic search powered by Context7 RAG. "
            "Returns relevant content ranked by semantic similarity to the query. "
            "Use this when learners want to find information across course materials."
        )

    @property
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        return {
            "query": ToolParameter(
                name="query",
                description="The search query describing what information is needed",
                type="string",
                required=True,
            ),
            "course_id": ToolParameter(
                name="course_id",
                description="Optional course ID to limit search to specific course",
                type="string",
                required=False,
            ),
            "limit": ToolParameter(
                name="limit",
                description="Maximum number of results to return (default 5)",
                type="integer",
                required=False,
            ),
            "filters": ToolParameter(
                name="filters",
                description="Optional metadata filters as JSON object",
                type="object",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Search course content using semantic search."""
        query = parameters.get("query")
        course_id = parameters.get("course_id")
        limit = parameters.get("limit", 5)
        filters = parameters.get("filters")

        if not query:
            raise ValueError("query is required")

        if self.context7_client is None:
            # Fallback to API-based search
            return await self._api_search(
                query=query,
                course_id=course_id,
                limit=limit,
                filters=filters,
                context=context,
            )

        try:
            results = await self.context7_client.search(
                query=query,
                course_id=course_id,
                limit=limit,
                filters=filters,
            )

            return {
                "success": True,
                "query": query,
                "results": [
                    {
                        "content_id": r.content_id,
                        "title": r.title,
                        "snippet": r.snippet,
                        "relevance_score": r.relevance_score,
                        "content_type": r.content_type,
                        "metadata": r.metadata,
                    }
                    for r in results
                ],
                "total_results": len(results),
            }
        except Exception as e:
            log.error("Context7 search failed", error=str(e))
            # Fallback to API
            return await self._api_search(
                query=query,
                course_id=course_id,
                limit=limit,
                filters=filters,
                context=context,
            )

    async def _api_search(
        self,
        query: str,
        course_id: Optional[str],
        limit: int,
        filters: Optional[Dict[str, Any]],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Fallback search using the main API."""
        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "query": query,
                    "limit": limit,
                }
                if course_id:
                    payload["course_id"] = course_id
                if filters:
                    payload["filters"] = filters

                response = await client.post(
                    f"{context.api_base_url}/search",
                    json=payload,
                    headers={"Authorization": f"Bearer {context.learner_id}"},
                    timeout=30.0,
                )

                if response.status_code != 200:
                    raise APIError(
                        f"Search failed: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "query": query,
                    "results": data.get("results", []),
                    "total_results": data.get("total", 0),
                }
        except Exception as e:
            log.error("API search failed", error=str(e))
            raise APIError(f"Search failed: {str(e)}")


class GetLearnerPathHandler(ToolHandler):
    """Handler for retrieving the learning path for a course."""

    @property
    def tool_name(self) -> str:
        return "get_learner_path"

    @property
    def tool_description(self) -> str:
        return (
            "Retrieves the recommended learning path for a course. "
            "Returns the ordered sequence of modules and topics with estimated "
            "completion times and prerequisites. Use this to show learners "
            "where they are and what's next."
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
            "learner_id": ToolParameter(
                name="learner_id",
                description="Optional learner ID for personalized recommendations",
                type="string",
                required=False,
            ),
        }

    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Retrieve the learning path for a course."""
        course_id = parameters.get("course_id")
        learner_id = parameters.get("learner_id") or context.learner_id

        if not course_id:
            raise ValueError("course_id is required")

        try:
            async with httpx.AsyncClient() as client:
                url = f"{context.api_base_url}/courses/{course_id}/learning-path"
                params = {}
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
                        f"Failed to retrieve learning path: {response.status_code}",
                        status_code=response.status_code,
                        response_body=response.text,
                    )

                data = response.json()
                return {
                    "success": True,
                    "course_id": course_id,
                    "learning_path": data.get("learning_path", []),
                    "total_modules": data.get("total_modules", 0),
                    "estimated_hours": data.get("estimated_hours", 0),
                    "current_position": data.get("current_position"),
                }
        except APIError:
            raise
        except Exception as e:
            log.error("Error retrieving learning path", error=str(e), course_id=course_id)
            raise APIError(f"Failed to retrieve learning path: {str(e)}")
