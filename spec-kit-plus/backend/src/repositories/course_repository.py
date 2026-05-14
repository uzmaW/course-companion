"""Course repository for data access operations."""

from typing import List, Optional, Dict, Any
from src.db import database


class CourseRepository:
    """Repository for course-related database operations."""

    async def get_course(self, course_id: str) -> Optional[Dict[str, Any]]:
        """Get a course by ID."""
        return await database.fetch_one(
            "SELECT * FROM courses WHERE id = :course_id",
            {"course_id": course_id},
        )

    async def get_courses(
        self,
        page: int = 1,
        limit: int = 20,
        difficulty: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Get paginated list of courses."""
        offset = (page - 1) * limit
        query = """
            SELECT c.*, COUNT(m.id) as module_count
            FROM courses c
            LEFT JOIN modules m ON m.course_id = c.id
            WHERE c.is_published = true
        """
        count_query = "SELECT COUNT(*) FROM courses WHERE is_published = true"
        params = {"limit": limit, "offset": offset}

        if difficulty:
            query += " AND c.difficulty = :difficulty"
            count_query += " AND difficulty = :difficulty"
            params["difficulty"] = difficulty

        if search:
            query += " AND (c.title ILIKE :search OR c.description ILIKE :search)"
            count_query += " AND (title ILIKE :search OR description ILIKE :search)"
            params["search"] = f"%{search}%"

        query += " GROUP BY c.id ORDER BY c.created_at DESC LIMIT :limit OFFSET :offset"

        return await database.fetch_all(query, params)

    async def create_course(self, course_data: Dict[str, Any]) -> str:
        """Create a new course and return its ID."""
        return await database.insert(
            """
            INSERT INTO courses (id, title, description, difficulty, estimated_hours, tags, is_published, created_at, updated_at)
            VALUES (:id, :title, :description, :difficulty, :estimated_hours, :tags, :is_published, NOW(), NOW())
            RETURNING id
            """,
            course_data,
        )

    async def update_course(self, course_id: str, updates: Dict[str, Any]) -> bool:
        """Update a course."""
        if not updates:
            return False

        updates["updated_at"] = "NOW()"
        updates["course_id"] = course_id

        fields = [f"{k} = :{k}" for k in updates.keys() if k != "course_id"]
        query = f"UPDATE courses SET {', '.join(fields)} WHERE id = :course_id"

        await database.execute(query, updates)
        return True

    async def delete_course(self, course_id: str) -> bool:
        """Delete a course."""
        await database.execute(
            "DELETE FROM courses WHERE id = :course_id",
            {"course_id": course_id},
        )
        return True

    async def get_modules(self, course_id: str) -> List[Dict[str, Any]]:
        """Get all modules for a course."""
        return await database.fetch_all(
            """
            SELECT m.*, COUNT(t.id) as topic_count
            FROM modules m
            LEFT JOIN topics t ON t.module_id = m.id
            WHERE m.course_id = :course_id
            GROUP BY m.id
            ORDER BY m.order_index
            """,
            {"course_id": course_id},
        )

    async def get_module(self, module_id: str) -> Optional[Dict[str, Any]]:
        """Get a module by ID."""
        return await database.fetch_one(
            "SELECT * FROM modules WHERE id = :module_id",
            {"module_id": module_id},
        )

    async def create_module(self, module_data: Dict[str, Any]) -> str:
        """Create a new module."""
        return await database.insert(
            """
            INSERT INTO modules (id, course_id, title, description, order_index, created_at, updated_at)
            VALUES (:id, :course_id, :title, :description, :order_index, NOW(), NOW())
            RETURNING id
            """,
            module_data,
        )

    async def get_topics(self, module_id: str) -> List[Dict[str, Any]]:
        """Get all topics for a module."""
        return await database.fetch_all(
            "SELECT * FROM topics WHERE module_id = :module_id ORDER BY order_index",
            {"module_id": module_id},
        )

    async def get_topic(self, topic_id: str) -> Optional[Dict[str, Any]]:
        """Get a topic by ID."""
        return await database.fetch_one(
            "SELECT * FROM topics WHERE id = :topic_id",
            {"topic_id": topic_id},
        )

    async def create_topic(self, topic_data: Dict[str, Any]) -> str:
        """Create a new topic."""
        return await database.insert(
            """
            INSERT INTO topics (id, module_id, title, content, content_type, order_index, estimated_minutes, learning_objectives, keywords, created_at, updated_at)
            VALUES (:id, :module_id, :title, :content, :content_type, :order_index, :estimated_minutes, :learning_objectives, :keywords, NOW(), NOW())
            RETURNING id
            """,
            topic_data,
        )

    async def get_learning_path(self, course_id: str) -> List[Dict[str, Any]]:
        """Get the learning path for a course."""
        return await database.fetch_all(
            """
            SELECT m.id as module_id, m.title as module_title, m.description as module_desc,
                   t.id as topic_id, t.title as topic_title, t.estimated_minutes, t.content_type
            FROM modules m
            LEFT JOIN topics t ON t.module_id = m.id
            WHERE m.course_id = :course_id
            ORDER BY m.order_index, t.order_index
            """,
            {"course_id": course_id},
        )

    async def search_content(
        self,
        query: str,
        course_id: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Search course content."""
        search_query = """
            SELECT t.id, t.title, LEFT(t.content, 200) as snippet,
                   c.id as course_id, c.title as course_title,
                   m.id as module_id, m.title as module_title
            FROM topics t
            INNER JOIN modules m ON m.id = t.module_id
            INNER JOIN courses c ON c.id = m.course_id
            WHERE t.content ILIKE :query OR t.title ILIKE :query
        """
        params = {"query": f"%{query}%", "limit": limit}

        if course_id:
            search_query += " AND c.id = :course_id"
            params["course_id"] = course_id

        search_query += " ORDER BY t.title LIMIT :limit"

        return await database.fetch_all(search_query, params)
