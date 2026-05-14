"""
Search Repository Module

This module provides search and discovery operations for courses and content,
including full-text search, filtering, and recommendation capabilities
for the Course Companion FTE application.
"""

from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc, asc, text, case
from sqlalchemy.orm import joinedload
from datetime import datetime, timedelta
from ..models import (
    Course, CourseModule, CourseLesson, Learner,
)
from ..schemas.course_schemas import CourseSearchParams


class SearchRepository:
    """
    Repository class for managing search and discovery operations.

    This class encapsulates all database operations related to content search,
    filtering, and discovery, providing methods for full-text search,
    faceted search, and personalized recommendations for the
    Course Companion FTE application.
    """

    def __init__(self, db: Session):
        """
        Initialize the SearchRepository with a database session.

        Args:
            db: SQLAlchemy database session for operations.
        """
        self.db = db

    def search_courses(
        self,
        search_params: CourseSearchParams,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Search courses with various filters and full-text search.

        Args:
            search_params: Search parameters including query, filters, and sorting.
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            Tuple of (course_list, total_count).
        """
        query = self.db.query(Course).filter(Course.is_published == True)

        # Full-text search on title and description
        if search_params.query:
            search_term = f"%{search_params.query}%"
            query = query.filter(
                or_(
                    Course.title.ilike(search_term),
                    Course.description.ilike(search_term),
                )
            )

        # Difficulty level filter
        if search_params.difficulty_level:
            query = query.filter(
                Course.difficulty == search_params.difficulty_level
            )

        # Language filter
        if search_params.language:
            query = query.filter(Course.language == search_params.language)

        # Price filter
        if search_params.is_free is not None:
            if search_params.is_free:
                query = query.filter(Course.price == 0)
            else:
                query = query.filter(Course.price > 0)

        # Rating filter
        if search_params.min_rating is not None:
            query = query.filter(Course.average_rating >= search_params.min_rating)

        # Get total count before pagination
        total_count = query.count()

        # Apply sorting
        sort_field_name = search_params.sort_by or "created_at"
        sort_field_map = {
            "created_at": Course.created_at,
            "title": Course.title,
            "price": Course.price,
            "average_rating": Course.average_rating,
            "enrollment_count": Course.enrollment_count,
        }
        sort_field = sort_field_map.get(sort_field_name, Course.created_at)
        sort_direction = desc if search_params.sort_order == "desc" else asc

        query = query.order_by(sort_direction(sort_field))

        # Apply pagination
        courses = query.offset(skip).limit(limit).all()

        # Convert to dictionaries with additional info
        results = []
        for course in courses:
            results.append(self._course_to_dict(course))

        return results, total_count

    def search_lessons(
        self,
        query_text: str,
        course_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Search for lessons across courses.

        Args:
            query_text: The search query.
            course_id: Optional course ID to limit search.
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of matching lessons with course context.
        """
        search_term = f"%{query_text}%"

        query = self.db.query(CourseLesson).join(
            CourseModule
        ).join(
            Course
        ).filter(
            Course.is_published == True
        ).filter(
            or_(
                CourseLesson.title.ilike(search_term),
                CourseLesson.content.ilike(search_term),
                CourseLesson.learning_objectives.ilike(search_term)
            )
        )

        if course_id:
            query = query.filter(Course.id == course_id)

        lessons = query.offset(skip).limit(limit).all()

        results = []
        for lesson in lessons:
            module = self.db.query(CourseModule).filter(
                CourseModule.id == lesson.module_id
            ).first()

            course = self.db.query(Course).filter(
                Course.id == module.course_id
            ).first() if module else None

            results.append({
                "lesson_id": lesson.id,
                "lesson_title": lesson.title,
                "lesson_type": lesson.content_type,
                "duration_minutes": lesson.estimated_minutes,
                "module_id": module.id if module else None,
                "module_title": module.title if module else None,
                "course_id": course.id if course else None,
                "course_title": course.title if course else None
            })

        return results

    def search_instructors(
        self,
        query_text: str,
        skip: int = 0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for instructors by name or bio.

        Args:
            query_text: The search query.
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of matching instructors with course counts.
        """
        search_term = f"%{query_text}%"

        # Note: This assumes there's an Instructor model or we search through courses
        # For now, returning empty list as instructor search depends on model structure
        return []

    def get_autocomplete_suggestions(
        self,
        query_text: str,
        limit: int = 10
    ) -> Dict[str, List[str]]:
        """
        Get autocomplete suggestions for search.

        Args:
            query_text: The partial search query.
            limit: Maximum suggestions per category.

        Returns:
            Dictionary with category keys and suggestion lists.
        """
        search_term = f"{query_text}%"

        suggestions = {
            "courses": [],
            "categories": [],
            "tags": []
        }

        # Course title suggestions
        course_titles = self.db.query(Course.title).filter(
            and_(
                Course.is_published == True,
                Course.title.ilike(search_term)
            )
        ).limit(limit).all()
        suggestions["courses"] = [t[0] for t in course_titles]

        # Tag suggestions (no separate categories/tags tables yet)
        tag_suggestions = self.db.query(
            Course.tags
        ).filter(
            Course.is_published == True
        ).all()
        all_tags = set()
        for row in tag_suggestions:
            if row.tags:
                all_tags.update(row.tags)
        suggestions["tags"] = sorted([t for t in all_tags if query_text.lower() in t.lower()])[:limit]

        return suggestions

    def get_trending_courses(
        self,
        limit: int = 10,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        Get trending courses based on recent enrollment or activity.

        Args:
            limit: Maximum number of courses to return.
            days: Number of days to consider for trending.

        Returns:
            List of trending courses.
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        # Get courses with most progress records in the time period
        trending = self.db.query(
            Course,
            func.count(LearnerProgress.id).label("activity_count")
        ).outerjoin(
            LearnerProgress,
            and_(LearnerProgress.course_id == Course.id, LearnerProgress.created_at >= cutoff_date)
        ).filter(
            Course.is_published == True
        ).group_by(
            Course.id
        ).order_by(
            desc("activity_count")
        ).limit(limit).all()

        return [
            {
                **self._course_to_dict(course),
                "recent_activity": activity_count
            }
            for course, activity_count in trending
        ]

    def get_recommended_courses(
        self,
        learner_id: int,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get personalized course recommendations for a learner.

        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of courses to return.

        Returns:
            List of recommended courses.
        """
        # Get courses the learner is already enrolled in
        enrolled_course_ids = self.db.query(
            LearnerProgress.course_id
        ).filter(
            LearnerProgress.learner_id == learner_id
        ).distinct().all()
        enrolled_set = set(c[0] for c in enrolled_course_ids if c[0])

        # Get categories of completed courses for recommendations
        completed_course_ids = self.db.query(
            LearnerProgress.course_id
        ).filter(
            and_(
                LearnerProgress.learner_id == learner_id,
                LearnerProgress.status == "completed"
            )
        ).distinct().all()

        # Find recommendations
        query = self.db.query(Course).filter(
            Course.is_published == True
        )

        # Exclude already enrolled courses
        if enrolled_set:
            query = query.filter(~Course.id.in_(enrolled_set))

        # Prioritize by enrollment count as a simple relevance signal
        query = query.order_by(desc(Course.enrollment_count))

        courses = query.limit(limit).all()

        return [self._course_to_dict(course) for course in courses]

    def get_similar_courses(
        self,
        course_id: int,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get courses similar to a given course.

        Args:
            course_id: The unique identifier of the source course.
            limit: Maximum number of similar courses to return.

        Returns:
            List of similar courses.
        """
        source_course = self.db.query(Course).filter(
            Course.id == course_id
        ).first()

        if not source_course:
            return []

        # Find similar courses based on difficulty
        query = self.db.query(Course).filter(
            and_(
                Course.is_published == True,
                Course.id != course_id,
                Course.difficulty == source_course.difficulty
            )
        ).limit(limit * 2)  # Get extra to allow for diversity

        courses = query.all()

        # Score and sort by similarity
        scored_courses = []
        for course in courses:
            score = 0
            if course.difficulty == source_course.difficulty:
                score += 2
            if course.language == source_course.language:
                score += 1
            scored_courses.append((course, score))

        # Sort by score and limit
        scored_courses.sort(key=lambda x: x[1], reverse=True)

        return [
            self._course_to_dict(course)
            for course, score in scored_courses[:limit]
        ]

    def get_courses_by_category(
        self,
        category_id: int,
        skip: int = 0,
        limit: int = 20,
        sort_by: str = "popular"
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Get all courses in a category with optional sorting.

        Args:
            category_id: The unique identifier of the category.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            sort_by: Sorting method (popular, newest, rating, price).

        Returns:
            Tuple of (course_list, total_count).
        """
        query = self.db.query(Course).filter(
            Course.is_published == True
        )

        # Filter by category if available
        if category_id:
            query = query.filter(Course.category_id == str(category_id))

        total_count = query.count()

        if sort_by == "popular":
            query = query.order_by(desc(Course.enrollment_count))
        elif sort_by == "newest":
            query = query.order_by(desc(Course.created_at))
        elif sort_by == "rating":
            query = query.order_by(desc(Course.average_rating))
        elif sort_by == "price_low":
            query = query.order_by(Course.price.asc())
        elif sort_by == "price_high":
            query = query.order_by(desc(Course.price))
        else:
            query = query.order_by(desc(Course.created_at))

        courses = query.offset(skip).limit(limit).all()

        return [self._course_to_dict(course) for course in courses], total_count

    def get_courses_by_tags(
        self,
        tag_names: List[str],
        match_all: bool = False,
        skip: int = 0,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get courses matching specific tags.

        Args:
            tag_names: List of tag names to search for.
            match_all: If True, require all tags; otherwise, any tag.
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of matching courses.
        """
        # Filter courses by tags stored in JSON column
        query = self.db.query(Course).filter(Course.is_published == True)
        courses = query.all()

        # Filter in-memory by tags
        filtered = []
        for course in courses:
            course_tags = course.tags or []
            if match_all:
                if all(t in course_tags for t in tag_names):
                    filtered.append(course)
            else:
                if any(t in course_tags for t in tag_names):
                    filtered.append(course)

        return [self._course_to_dict(course) for course in filtered[skip:skip+limit]]

    def get_popular_tags(
        self,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get the most popular tags across all courses.

        Args:
            limit: Maximum number of tags to return.

        Returns:
            List of tags with usage counts.
        """
        courses = self.db.query(Course).filter(Course.is_published == True).all()

        tag_counts: Dict[str, int] = {}
        for course in courses:
            for tag in (course.tags or []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

        sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:limit]

        return [
            {
                "id": idx,
                "name": tag,
                "course_count": count
            }
            for idx, (tag, count) in enumerate(sorted_tags)
        ]

    def get_all_categories(self) -> List[Dict[str, Any]]:
        """
        Get all course categories with course counts.

        Returns:
            List of categories with metadata.
        """
        # Return empty list until categories model is properly set up
        return []

    def _course_to_dict(self, course: Course) -> Dict[str, Any]:
        """
        Convert a Course model to a dictionary with additional computed fields.

        Args:
            course: The Course model instance.

        Returns:
            Dictionary representation of the course.
        """
        # Get lesson count
        lesson_count = self.db.query(func.count(CourseLesson.id)).join(
            CourseModule
        ).filter(
            CourseModule.course_id == course.id
        ).scalar() or 0

        # Get module count
        module_count = self.db.query(func.count(CourseModule.id)).filter(
            CourseModule.course_id == course.id
        ).scalar() or 0

        return {
            "id": course.id,
            "title": course.title,
            "short_description": course.short_description or "",
            "description": course.description,
            "thumbnail_url": course.thumbnail_url or "",
            "preview_video_url": course.preview_video_url or "",
            "difficulty_level": course.difficulty,
            "language": course.language,
            "duration_hours": course.estimated_hours,
            "price": course.price,
            "currency": course.currency,
            "average_rating": float(course.average_rating) if course.average_rating else 0.0,
            "review_count": course.review_count or 0,
            "enrollment_count": course.enrollment_count or 0,
            "lesson_count": lesson_count,
            "module_count": module_count,
            "category_id": course.category_id,
            "instructor_id": course.instructor_id,
            "is_published": course.is_published,
            "is_featured": course.is_featured,
            "created_at": course.created_at.isoformat() if course.created_at else "",
            "updated_at": course.updated_at.isoformat() if course.updated_at else "",
            "published_at": course.published_at.isoformat() if course.published_at else "",
            "tags": course.tags or []
        }