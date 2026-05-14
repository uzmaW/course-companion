"""
Context7 client for RAG-powered content retrieval.

This module provides integration with Context7, which powers the semantic
search and retrieval capabilities for course content. Context7 enables
grounding AI responses in authoritative course materials.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx
from pydantic import BaseModel

log = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """Represents a search result from Context7."""

    content_id: str
    content_type: str
    title: str
    snippet: str
    relevance_score: float
    metadata: Dict[str, Any]
    full_content: Optional[str] = None


@dataclass
class ContentReference:
    """Reference to a piece of course content."""

    id: str
    type: str
    title: str
    course_id: str
    module_id: Optional[str]
    topic_id: Optional[str]
    content: str
    metadata: Dict[str, Any]


class Context7Config(BaseModel):
    """Configuration for Context7 client."""

    host: str = "http://localhost:8001"
    api_key: Optional[str] = None
    index_name: str = "course_content"
    timeout: float = 30.0
    max_results: int = 10
    min_relevance_score: float = 0.5


class Context7Client:
    """Client for interacting with Context7 RAG service.

    Context7 provides semantic search and content retrieval capabilities.
    This client handles communication with the Context7 API for:
    - Semantic search across course content
    - Content retrieval by ID
    - Index management
    - Query expansion and refinement
    """

    def __init__(
        self,
        host: Optional[str] = None,
        api_key: Optional[str] = None,
        index_name: str = "course_content",
    ):
        """Initialize the Context7 client.

        Args:
            host: Base URL of the Context7 service.
            api_key: API key for authentication (if required).
            index_name: Name of the content index to query.
        """
        self.host = host or "http://localhost:8001"
        self.api_key = api_key
        self.index_name = index_name
        self.http_client = httpx.AsyncClient(timeout=30.0)

    def _get_headers(self) -> Dict[str, str]:
        """Get request headers including authentication."""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    async def health_check(self) -> bool:
        """Check if Context7 service is healthy.

        Returns:
            True if the service is healthy, False otherwise.
        """
        try:
            response = await self.http_client.get(
                f"{self.host}/health",
                headers=self._get_headers(),
            )
            return response.status_code == 200
        except Exception as e:
            log.error("Context7 health check failed", error=str(e))
            return False

    async def search(
        self,
        query: str,
        course_id: Optional[str] = None,
        limit: int = 10,
        filters: Optional[Dict[str, Any]] = None,
        min_score: float = 0.5,
    ) -> List[SearchResult]:
        """Search course content using semantic search.

        Performs a semantic search across indexed course content to find
        the most relevant results for the given query.

        Args:
            query: The search query string.
            course_id: Optional course ID to limit search scope.
            limit: Maximum number of results to return.
            filters: Optional metadata filters to apply.
            min_score: Minimum relevance score threshold.

        Returns:
            List of SearchResult objects ranked by relevance.
        """
        try:
            payload = {
                "query": query,
                "index_name": self.index_name,
                "limit": limit,
                "min_score": min_score,
            }

            if course_id:
                payload["filters"] = {"course_id": course_id}
            if filters:
                payload["filters"] = filters

            response = await self.http_client.post(
                f"{self.host}/search",
                json=payload,
                headers=self._get_headers(),
            )

            if response.status_code != 200:
                log.error(
                    "Context7 search failed",
                    status_code=response.status_code,
                    response=response.text,
                )
                return []

            data = response.json()
            results = []

            for item in data.get("results", []):
                results.append(
                    SearchResult(
                        content_id=item.get("id", ""),
                        content_type=item.get("type", "document"),
                        title=item.get("title", ""),
                        snippet=item.get("snippet", ""),
                        relevance_score=item.get("score", 0.0),
                        metadata=item.get("metadata", {}),
                    )
                )

            log.info(
                "Context7 search completed",
                query=query[:100],
                result_count=len(results),
            )

            return results
        except Exception as e:
            log.error("Context7 search error", error=str(e), exc_info=True)
            return []

    async def get_content(
        self,
        content_id: str,
        include_metadata: bool = True,
    ) -> Optional[ContentReference]:
        """Retrieve a specific piece of content by ID.

        Fetches the full content for a given content ID from the index.

        Args:
            content_id: The unique identifier of the content.
            include_metadata: Whether to include metadata in the response.

        Returns:
            ContentReference object if found, None otherwise.
        """
        try:
            response = await self.http_client.get(
                f"{self.host}/content/{content_id}",
                params={"include_metadata": include_metadata},
                headers=self._get_headers(),
            )

            if response.status_code == 404:
                log.warning("Content not found", content_id=content_id)
                return None

            if response.status_code != 200:
                log.error(
                    "Context7 get_content failed",
                    content_id=content_id,
                    status_code=response.status_code,
                )
                return None

            data = response.json()
            return ContentReference(
                id=data.get("id", ""),
                type=data.get("type", "document"),
                title=data.get("title", ""),
                course_id=data.get("course_id", ""),
                module_id=data.get("module_id"),
                topic_id=data.get("topic_id"),
                content=data.get("content", ""),
                metadata=data.get("metadata", {}),
            )
        except Exception as e:
            log.error("Context7 get_content error", error=str(e), content_id=content_id)
            return None

    async def get_course_content(
        self,
        course_id: str,
        module_id: Optional[str] = None,
        topic_id: Optional[str] = None,
        include_completed: bool = True,
    ) -> List[ContentReference]:
        """Get all content for a specific course, module, or topic.

        Retrieves the content hierarchy for a course, optionally filtered
        to a specific module or topic.

        Args:
            course_id: The course ID to fetch content for.
            module_id: Optional module ID to filter content.
            topic_id: Optional topic ID to filter content.
            include_completed: Whether to include completed content.

        Returns:
            List of ContentReference objects.
        """
        try:
            params = {
                "course_id": course_id,
                "include_completed": include_completed,
            }
            if module_id:
                params["module_id"] = module_id
            if topic_id:
                params["topic_id"] = topic_id

            response = await self.http_client.get(
                f"{self.host}/course/{course_id}/content",
                params=params,
                headers=self._get_headers(),
            )

            if response.status_code != 200:
                log.error(
                    "Context7 get_course_content failed",
                    course_id=course_id,
                    status_code=response.status_code,
                )
                return []

            data = response.json()
            contents = []

            for item in data.get("contents", []):
                contents.append(
                    ContentReference(
                        id=item.get("id", ""),
                        type=item.get("type", "document"),
                        title=item.get("title", ""),
                        course_id=item.get("course_id", course_id),
                        module_id=item.get("module_id"),
                        topic_id=item.get("topic_id"),
                        content=item.get("content", ""),
                        metadata=item.get("metadata", {}),
                    )
                )

            return contents
        except Exception as e:
            log.error(
                "Context7 get_course_content error",
                error=str(e),
                course_id=course_id,
            )
            return []

    async def get_related_content(
        self,
        content_id: str,
        limit: int = 5,
    ) -> List[SearchResult]:
        """Get content related to a specific piece of content.

        Uses semantic similarity to find related content items.

        Args:
            content_id: The source content ID.
            limit: Maximum number of related items to return.

        Returns:
            List of related SearchResult objects.
        """
        try:
            response = await self.http_client.get(
                f"{self.host}/content/{content_id}/related",
                params={"limit": limit},
                headers=self._get_headers(),
            )

            if response.status_code != 200:
                return []

            data = response.json()
            results = []

            for item in data.get("related", []):
                results.append(
                    SearchResult(
                        content_id=item.get("id", ""),
                        content_type=item.get("type", "document"),
                        title=item.get("title", ""),
                        snippet=item.get("snippet", ""),
                        relevance_score=item.get("score", 0.0),
                        metadata=item.get("metadata", {}),
                    )
                )

            return results
        except Exception as e:
            log.error(
                "Context7 get_related_content error",
                error=str(e),
                content_id=content_id,
            )
            return []

    async def index_content(
        self,
        content: str,
        metadata: Dict[str, Any],
        content_id: Optional[str] = None,
    ) -> bool:
        """Index new content into the Context7 knowledge base.

        Adds new content to the index for future retrieval.

        Args:
            content: The content text to index.
            metadata: Metadata for the content (course_id, type, etc.).
            content_id: Optional explicit content ID.

        Returns:
            True if indexing was successful, False otherwise.
        """
        try:
            payload = {
                "content": content,
                "metadata": metadata,
                "index_name": self.index_name,
            }
            if content_id:
                payload["id"] = content_id

            response = await self.http_client.post(
                f"{self.host}/index",
                json=payload,
                headers=self._get_headers(),
            )

            success = response.status_code == 200
            if not success:
                log.error(
                    "Context7 indexing failed",
                    status_code=response.status_code,
                    response=response.text,
                )

            return success
        except Exception as e:
            log.error("Context7 indexing error", error=str(e))
            return False

    async def delete_content(self, content_id: str) -> bool:
        """Remove content from the index.

        Args:
            content_id: The ID of the content to remove.

        Returns:
            True if deletion was successful, False otherwise.
        """
        try:
            response = await self.http_client.delete(
                f"{self.host}/content/{content_id}",
                headers=self._get_headers(),
            )

            success = response.status_code == 200
            if not success:
                log.error(
                    "Context7 delete failed",
                    content_id=content_id,
                    status_code=response.status_code,
                )

            return success
        except Exception as e:
            log.error(
                "Context7 delete error",
                error=str(e),
                content_id=content_id,
            )
            return False

    async def close(self) -> None:
        """Close the HTTP client connection."""
        await self.http_client.aclose()
