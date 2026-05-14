"""
Course management routes.

This module provides endpoints for managing courses, modules, and topics.
"""

from typing import List, Optional
from uuid import uuid4
from collections import defaultdict

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from src.db import database

router = APIRouter()


class CourseCreate(BaseModel):
    """Request model for creating a course."""

    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., max_length=2000)
    thumbnail_url: Optional[str] = None
    difficulty: str = Field(default="beginner", pattern="^(beginner|intermediate|advanced)$")
    estimated_hours: int = Field(default=0, ge=0)
    tags: List[str] = []


class CourseUpdate(BaseModel):
    """Request model for updating a course."""

    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    thumbnail_url: Optional[str] = None
    difficulty: Optional[str] = Field(None, pattern="^(beginner|intermediate|advanced)$")
    estimated_hours: Optional[int] = Field(None, ge=0)
    tags: Optional[List[str]] = None
    is_published: Optional[bool] = None


class CourseResponse(BaseModel):
    """Response model for a course."""

    id: str
    title: str
    description: str
    thumbnail_url: Optional[str]
    difficulty: str
    estimated_hours: int
    tags: List[str]
    is_published: bool
    created_at: str
    updated_at: str
    total_modules: int = 0


class ModuleCreate(BaseModel):
    """Request model for creating a module."""

    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    order_index: int = Field(0, ge=0)


class TopicCreate(BaseModel):
    """Request model for creating a topic."""

    title: str = Field(..., min_length=1, max_length=200)
    content: str
    content_type: str = Field(default="text", pattern="^(text|video|interactive|quiz)$")
    order_index: int = Field(0, ge=0)
    estimated_minutes: int = Field(default=5, ge=1)


@router.get("", response_model=List[CourseResponse])
async def list_courses(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    difficulty: Optional[str] = Query(None, pattern="^(beginner|intermediate|advanced)$"),
    search: Optional[str] = Query(None, max_length=100),
):
    """List all published courses with optional filtering."""
    offset = (page - 1) * limit

    query = """
        SELECT c.*,
               COUNT(m.id) as total_modules
        FROM courses c
        LEFT JOIN modules m ON m.course_id = c.id
        WHERE c.is_published = true
    """
    count_query = "SELECT COUNT(*) FROM courses WHERE is_published = true"
    params = {}

    if difficulty:
        query += " AND c.difficulty = :difficulty"
        count_query += " AND difficulty = :difficulty"
        params["difficulty"] = difficulty

    if search:
        query += " AND (c.title ILIKE :search OR c.description ILIKE :search)"
        count_query += " AND (title ILIKE :search OR description ILIKE :search)"
        params["search"] = f"%{search}%"

    query += " GROUP BY c.id ORDER BY c.created_at DESC LIMIT :limit OFFSET :offset"
    params["limit"] = limit
    params["offset"] = offset

    courses = await database.fetch_all(query, params)

    return [
        CourseResponse(
            id=c["id"],
            title=c["title"],
            description=c["description"],
            thumbnail_url=c["thumbnail_url"],
            difficulty=c["difficulty"],
            estimated_hours=c["estimated_hours"],
            tags=c["tags"] or [],
            is_published=c["is_published"],
            created_at=c["created_at"].isoformat() if c["created_at"] else "",
            updated_at=c["updated_at"].isoformat() if c["updated_at"] else "",
            total_modules=c["total_modules"] or 0,
        )
        for c in courses
    ]


@router.get("/{course_id}", response_model=CourseResponse)
async def get_course(course_id: str):
    """Get details of a specific course."""
    course = await database.fetch_one(
        """
        SELECT c.*,
               COUNT(m.id) as total_modules
        FROM courses c
        LEFT JOIN modules m ON m.course_id = c.id
        WHERE c.id = :course_id
        GROUP BY c.id
        """,
        {"course_id": course_id},
    )

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    return CourseResponse(
        id=course["id"],
        title=course["title"],
        description=course["description"],
        thumbnail_url=course["thumbnail_url"],
        difficulty=course["difficulty"],
        estimated_hours=course["estimated_hours"],
        tags=course["tags"] or [],
        is_published=course["is_published"],
        created_at=course["created_at"].isoformat() if course["created_at"] else "",
        updated_at=course["updated_at"].isoformat() if course["updated_at"] else "",
        total_modules=course["total_modules"] or 0,
    )


@router.post("", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(course_data: CourseCreate):
    """Create a new course."""
    course_id = str(uuid4())

    await database.insert(
        """
        INSERT INTO courses (id, title, description, thumbnail_url, difficulty, estimated_hours, tags, is_published, created_at, updated_at)
        VALUES (:id, :title, :description, :thumbnail_url, :difficulty, :estimated_hours, :tags, false, NOW(), NOW())
        """,
        {
            "id": course_id,
            "title": course_data.title,
            "description": course_data.description,
            "thumbnail_url": course_data.thumbnail_url,
            "difficulty": course_data.difficulty,
            "estimated_hours": course_data.estimated_hours,
            "tags": course_data.tags,
        },
    )

    return await get_course(course_id)


@router.put("/{course_id}", response_model=CourseResponse)
async def update_course(course_id: str, course_data: CourseUpdate):
    """Update a course."""
    # Verify course exists
    existing = await database.fetch_one(
        "SELECT id FROM courses WHERE id = :course_id",
        {"course_id": course_id},
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    # Build dynamic update query
    update_fields = []
    params = {"course_id": course_id}

    if course_data.title is not None:
        update_fields.append("title = :title")
        params["title"] = course_data.title
    if course_data.description is not None:
        update_fields.append("description = :description")
        params["description"] = course_data.description
    if course_data.thumbnail_url is not None:
        update_fields.append("thumbnail_url = :thumbnail_url")
        params["thumbnail_url"] = course_data.thumbnail_url
    if course_data.difficulty is not None:
        update_fields.append("difficulty = :difficulty")
        params["difficulty"] = course_data.difficulty
    if course_data.estimated_hours is not None:
        update_fields.append("estimated_hours = :estimated_hours")
        params["estimated_hours"] = course_data.estimated_hours
    if course_data.tags is not None:
        update_fields.append("tags = :tags")
        params["tags"] = course_data.tags
    if course_data.is_published is not None:
        update_fields.append("is_published = :is_published")
        params["is_published"] = course_data.is_published

    if update_fields:
        update_fields.append("updated_at = NOW()")
        query = f"UPDATE courses SET {', '.join(update_fields)} WHERE id = :course_id"
        await database.execute(query, params)

    return await get_course(course_id)


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(course_id: str):
    """Delete a course and all its content."""
    # Verify course exists
    existing = await database.fetch_one(
        "SELECT id FROM courses WHERE id = :course_id",
        {"course_id": course_id},
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    await database.execute(
        "DELETE FROM courses WHERE id = :course_id",
        {"course_id": course_id},
    )


@router.get("/{course_id}/modules")
async def get_course_modules(course_id: str):
    """Get all modules for a course."""
    # Verify course exists
    course = await database.fetch_one(
        "SELECT id FROM courses WHERE id = :course_id",
        {"course_id": course_id},
    )
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    modules = await database.fetch_all(
        """
        SELECT m.*,
               COUNT(t.id) as total_topics
        FROM modules m
        LEFT JOIN topics t ON t.module_id = m.id
        WHERE m.course_id = :course_id
        GROUP BY m.id
        ORDER BY m.order_index
        """,
        {"course_id": course_id},
    )

    return [
        {
            "id": m["id"],
            "title": m["title"],
            "description": m["description"],
            "order_index": m["order_index"],
            "total_topics": m["total_topics"] or 0,
        }
        for m in modules
    ]


@router.post("/{course_id}/modules", status_code=status.HTTP_201_CREATED)
async def create_module(course_id: str, module_data: ModuleCreate):
    """Create a new module in a course."""
    # Verify course exists
    course = await database.fetch_one(
        "SELECT id FROM courses WHERE id = :course_id",
        {"course_id": course_id},
    )
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    module_id = str(uuid4())

    await database.insert(
        """
        INSERT INTO modules (id, course_id, title, description, order_index, created_at, updated_at)
        VALUES (:id, :course_id, :title, :description, :order_index, NOW(), NOW())
        """,
        {
            "id": module_id,
            "course_id": course_id,
            "title": module_data.title,
            "description": module_data.description,
            "order_index": module_data.order_index,
        },
    )

    return {
        "id": module_id,
        "course_id": course_id,
        "title": module_data.title,
        "description": module_data.description,
        "order_index": module_data.order_index,
    }


@router.get("/{course_id}/content")
async def get_course_content(
    course_id: str,
    module_id: Optional[str] = None,
    topic_id: Optional[str] = None,
    depth: str = Query("standard", pattern="^(brief|standard|detailed)$"),
):
    """Get course content with optional filtering."""
    # Verify course exists
    course = await database.fetch_one(
        "SELECT id, title FROM courses WHERE id = :course_id",
        {"course_id": course_id},
    )
    if not course:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Course not found",
        )

    content = []

    if depth in ("standard", "detailed"):
        # Get modules
        modules_query = """
            SELECT id, title, description, order_index
            FROM modules
            WHERE course_id = :course_id
            ORDER BY order_index
        """
        modules_params = {"course_id": course_id}

        if module_id:
            modules_query += " AND id = :module_id"
            modules_params["module_id"] = module_id

        modules = await database.fetch_all(modules_query, modules_params)

        for module in modules:
            module_content = {
                "id": module["id"],
                "title": module["title"],
                "type": "module",
                "topics": [],
            }

            # Get topics for each module
            topics_query = """
                SELECT id, title, content, content_type, order_index, estimated_minutes
                FROM topics
                WHERE module_id = :module_id
                ORDER BY order_index
            """
            topics_params = {"module_id": module["id"]}

            if topic_id:
                topics_query += " AND id = :topic_id"
                topics_params["topic_id"] = topic_id

            topics = await database.fetch_all(topics_query, topics_params)

            for topic in topics:
                topic_data = {
                    "id": topic["id"],
                    "title": topic["title"],
                    "type": topic["content_type"],
                    "order_index": topic["order_index"],
                    "estimated_minutes": topic["estimated_minutes"],
                }

                if depth == "detailed":
                    topic_data["content"] = topic["content"]

                module_content["topics"].append(topic_data)

            content.append(module_content)

    return {
        "course_id": course_id,
        "course_title": course["title"],
        "content": content,
    }


@router.get("/{course_id}/learning-path")
async def get_learning_path(
    course_id: str,
    learner_id: Optional[str] = None,
):
    """Get the recommended learning path for a course."""
    # Get all modules and topics in order
    path = await database.fetch_all(
        """
        SELECT m.id as module_id, m.title as module_title, m.description as module_desc,
               t.id as topic_id, t.title as topic_title, t.estimated_minutes,
               t.content_type
        FROM modules m
        LEFT JOIN topics t ON t.module_id = m.id
        WHERE m.course_id = :course_id
        ORDER BY m.order_index, t.order_index
        """,
        {"course_id": course_id},
    )

    if not path:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Course not found",
        )

    # Group by module
    learning_path = []
    current_module = None

    for item in path:
        if current_module is None or current_module["id"] != item["module_id"]:
            if current_module:
                learning_path.append(current_module)
            current_module = {
                "id": item["module_id"],
                "title": item["module_title"],
                "description": item["module_desc"],
                "topics": [],
            }

        if item["topic_id"]:
            current_module["topics"].append({
                "id": item["topic_id"],
                "title": item["topic_title"],
                "estimated_minutes": item["estimated_minutes"],
                "content_type": item["content_type"],
            })

    if current_module:
        learning_path.append(current_module)

    # Calculate totals
    total_modules = len(learning_path)
    total_topics = sum(len(m["topics"]) for m in learning_path)
    estimated_hours = sum(
        sum(t["estimated_minutes"] for t in m["topics"])
        for m in learning_path
    ) / 60

    # Get learner's current position if specified
    current_position = None
    if learner_id:
        progress = await database.fetch_one(
            """
            SELECT current_module_id, current_topic_id
            FROM learner_progress
            WHERE learner_id = :learner_id AND course_id = :course_id
            """,
            {"learner_id": learner_id, "course_id": course_id},
        )
        if progress:
            current_position = {
                "module_id": progress["current_module_id"],
                "topic_id": progress["current_topic_id"],
            }

    return {
        "course_id": course_id,
        "learning_path": learning_path,
        "total_modules": total_modules,
        "total_topics": total_topics,
        "estimated_hours": round(estimated_hours, 1),
        "current_position": current_position,
    }
