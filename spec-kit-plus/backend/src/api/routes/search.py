"""
Search routes.

This module provides endpoints for searching across course content
using semantic search powered by Context7.
"""

from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from src.db import database

router = APIRouter()


class SearchRequest(BaseModel):
    """Request model for searching content."""

    query: str = Field(..., min_length=1, max_length=500, description="Search query")
    course_id: Optional[str] = Field(None, description="Limit search to specific course")
    limit: int = Field(10, ge=1, le=50, description="Maximum results")
    filters: Optional[dict] = Field(None, description="Metadata filters")


class SearchResult(BaseModel):
    """A single search result."""

    content_id: str
    content_type: str  # course, module, topic, lesson
    title: str
    snippet: str
    relevance_score: float
    course_id: str
    course_title: str
    module_id: Optional[str]
    module_title: Optional[str]
    url: Optional[str]


class SearchResponse(BaseModel):
    """Response model for search results."""

    query: str
    total_results: int
    results: list[SearchResult]
    suggestions: list[str]


@router.post("")
async def search_content(request: SearchRequest):
    """Search across course content using semantic search."""
    # In production, this would call Context7
    # For now, we'll do a simple text search

    # Build query
    query = """
        SELECT
            t.id as content_id,
            'topic' as content_type,
            t.title,
            LEFT(t.content, 200) as snippet,
            0.9 as relevance_score,
            c.id as course_id,
            c.title as course_title,
            m.id as module_id,
            m.title as module_title
        FROM topics t
        INNER JOIN modules m ON m.id = t.module_id
        INNER JOIN courses c ON c.id = m.course_id
        WHERE t.content ILIKE :query OR t.title ILIKE :query
    """
    params = {"query": f"%{request.query}%"}

    if request.course_id:
        query += " AND c.id = :course_id"
        params["course_id"] = request.course_id

    query += " ORDER BY relevance_score DESC LIMIT :limit"
    params["limit"] = request.limit

    results = await database.fetch_all(query, params)

    # Generate suggestions based on search
    suggestions = []
    if len(results) == 0:
        # Suggest related topics
        suggestions = [
            f"Try different keywords for {request.query}",
            "Browse course catalog for related topics",
        ]

    return SearchResponse(
        query=request.query,
        total_results=len(results),
        results=[
            SearchResult(
                content_id=r["content_id"],
                content_type=r["content_type"],
                title=r["title"],
                snippet=r["snippet"] + "..." if r["snippet"] else "",
                relevance_score=r["relevance_score"],
                course_id=r["course_id"],
                course_title=r["course_title"],
                module_id=r["module_id"],
                module_title=r["module_title"],
                url=f"/course/{r['course_id']}/learn/{r['module_id']}/{r['content_id']}",
            )
            for r in results
        ],
        suggestions=suggestions,
    )


@router.get("")
async def search_get(
    q: str = Query(..., min_length=1, max_length=500),
    course_id: Optional[str] = None,
    limit: int = Query(10, ge=1, le=50),
):
    """Search content (GET method)."""
    return await search_content(
        SearchRequest(query=q, course_id=course_id, limit=limit)
    )


@router.get("/suggestions")
async def get_search_suggestions(
    q: str = Query(..., min_length=2, max_length=100),
    course_id: Optional[str] = None,
    limit: int = Query(5, ge=1, le=10),
):
    """Get search suggestions based on partial query."""
    # Get matching topic titles
    query = """
        SELECT DISTINCT t.title
        FROM topics t
        INNER JOIN modules m ON m.id = t.module_id
        INNER JOIN courses c ON c.id = m.course_id
        WHERE t.title ILIKE :query
    """
    params = {"query": f"{q}%"}

    if course_id:
        query += " AND c.id = :course_id"
        params["course_id"] = course_id

    query += f" ORDER BY t.title LIMIT {limit}"

    titles = await database.fetch_all(query, params)

    # Also get matching course titles
    course_query = """
        SELECT title
        FROM courses
        WHERE title ILIKE :query AND is_published = true
    """
    course_params = {"query": f"{q}%"}

    courses = await database.fetch_all(course_query, course_params)

    # Combine and deduplicate
    suggestions = list(set([t["title"] for t in titles] + [c["title"] for c in courses]))
    suggestions.sort()

    return {
        "query": q,
        "suggestions": suggestions[:limit],
    }


@router.get("/popular")
async def get_popular_searches(
    limit: int = Query(10, ge=1, le=50),
):
    """Get popular search terms."""
    # In production, this would track actual searches
    # For now, return static popular topics
    popular = [
        "Python basics",
        "Variables and data types",
        "Control flow",
        "Functions",
        "Object-oriented programming",
        "Data structures",
        "Web development",
        "Machine learning",
        "Database design",
        "API development",
    ]

    return {
        "popular_searches": popular[:limit],
    }


@router.get("/recent")
async def get_recent_searches(
    learner_id: str,
    limit: int = Query(10, ge=1, le=50),
):
    """Get recent searches for a learner."""
    searches = await database.fetch_all(
        """
        SELECT query, searched_at, result_count
        FROM search_history
        WHERE learner_id = :learner_id
        ORDER BY searched_at DESC
        LIMIT :limit
        """,
        {"learner_id": learner_id, "limit": limit},
    )

    return {
        "learner_id": learner_id,
        "recent_searches": [
            {
                "query": s["query"],
                "searched_at": s["searched_at"].isoformat() if s["searched_at"] else None,
                "result_count": s["result_count"],
            }
            for s in searches
        ],
    }


@router.post("/history")
async def record_search(
    learner_id: str,
    query: str,
    result_count: int,
):
    """Record a search for history tracking."""
    await database.insert(
        """
        INSERT INTO search_history (learner_id, query, result_count, searched_at)
        VALUES (:learner_id, :query, :result_count, NOW())
        """,
        {"learner_id": learner_id, "query": query, "result_count": result_count},
    )

    return {"success": True}


@router.delete("/history")
async def clear_search_history(learner_id: str):
    """Clear search history for a learner."""
    await database.execute(
        "DELETE FROM search_history WHERE learner_id = :learner_id",
        {"learner_id": learner_id},
    )

    return {"success": True, "message": "Search history cleared"}
