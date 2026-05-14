"""
Search Service Module

This module provides business logic for search and discovery operations,
including course search, recommendations, and content discovery
for the Course Companion FTE application.
"""

from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session

from ..repositories import SearchRepository, ProgressRepository, CourseRepository
from ..schemas.course_schemas import CourseSearchParams


class SearchService:
    """
    Service class for managing search and discovery business logic.
    
    This class encapsulates all business operations related to content search,
    filtering, and discovery, providing methods for full-text search,
    personalized recommendations, and trending content for the 
    Course Companion FTE application.
    """
    
    def __init__(self, db: Session):
        """
        Initialize the SearchService with dependencies.
        
        Args:
            db: SQLAlchemy database session.
        """
        self.db = db
        self.search_repo = SearchRepository(db)
        self.progress_repo = ProgressRepository(db)
        self.course_repo = CourseRepository(db)
    
    # Course Search Methods
    
    def search_courses(
        self,
        search_params: CourseSearchParams,
        skip: int = 0,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Search for courses with various filters.
        
        Args:
            search_params: Search parameters including query and filters.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            Dictionary containing search results and metadata.
        """
        results, total_count = self.search_repo.search_courses(
            search_params, skip, limit
        )
        
        return {
            "courses": results,
            "total_count": total_count,
            "page": (skip // limit) + 1,
            "page_size": limit,
            "total_pages": (total_count + limit - 1) // limit
        }
    
    def search_courses_simple(
        self,
        query: str,
        category: Optional[str] = None,
        difficulty: Optional[str] = None,
        skip: int = 0,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Simple course search with common filters.
        
        Args:
            query: The search query.
            category: Optional category name or ID.
            difficulty: Optional difficulty level.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            Dictionary containing search results.
        """
        from ..schemas.course_schemas import CourseSearchParams
        from ..models import CourseCategory
        
        category_id = None
        if category:
            cat = self.db.query(CourseCategory).filter(
                CourseCategory.name.ilike(f"%{category}%")
            ).first()
            category_id = cat.id if cat else None
        
        params = CourseSearchParams(
            query=query,
            category_id=category_id,
            difficulty_level=difficulty
        )
        
        return self.search_courses(params, skip, limit)
    
    def search_lessons(
        self,
        query: str,
        course_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Search for lessons across courses.
        
        Args:
            query: The search query.
            course_id: Optional course ID to limit search.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of matching lessons.
        """
        return self.search_repo.search_lessons(query, course_id, skip, limit)
    
    # Autocomplete and Suggestions
    
    def get_autocomplete_suggestions(
        self,
        query: str,
        limit: int = 10
    ) -> Dict[str, List[str]]:
        """
        Get autocomplete suggestions for search.
        
        Args:
            query: The partial search query.
            limit: Maximum suggestions per category.
            
        Returns:
            Dictionary with suggestion categories.
        """
        return self.search_repo.get_autocomplete_suggestions(query, limit)
    
    def get_search_history(
        self,
        learner_id: int,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get a learner's search history.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of history items.
            
        Returns:
            List of search history items.
        """
        # This would typically be stored in a separate table
        # For now, return empty list as placeholder
        return []
    
    def add_to_search_history(
        self,
        learner_id: int,
        query: str,
        result_count: int = 0
    ) -> bool:
        """
        Add a search query to history.
        
        Args:
            learner_id: The unique identifier of the learner.
            query: The search query.
            result_count: Number of results returned.
            
        Returns:
            True if successful.
        """
        # This would typically save to a search history table
        return True
    
    # Discovery and Recommendations
    
    def get_trending_courses(
        self,
        limit: int = 10,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        Get trending courses based on recent activity.
        
        Args:
            limit: Maximum number of courses.
            days: Days to consider for trending.
            
        Returns:
            List of trending courses.
        """
        return self.search_repo.get_trending_courses(limit, days)
    
    def get_recommended_courses(
        self,
        learner_id: int,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        Get personalized course recommendations.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of courses.
            
        Returns:
            Dictionary containing recommended courses.
        """
        recommendations = self.search_repo.get_recommended_courses(learner_id, limit)
        
        return {
            "courses": recommendations,
            "total_count": len(recommendations)
        }
    
    def get_similar_courses(
        self,
        course_id: int,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get courses similar to a given course.
        
        Args:
            course_id: The unique identifier of the source course.
            limit: Maximum number of similar courses.
            
        Returns:
            List of similar courses.
        """
        return self.search_repo.get_similar_courses(course_id, limit)
    
    def get_courses_for_you(
        self,
        learner_id: int,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        Get personalized "Courses For You" section.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of courses.
            
        Returns:
            Dictionary with different course categories.
        """
        # Get recommendations
        recommendations = self.search_repo.get_recommended_courses(learner_id, limit)
        
        # Get trending
        trending = self.search_repo.get_trending_courses(limit)
        
        # Get newly published
        from ..models import Course
        new_courses = self.db.query(Course).filter(
            and_(
                Course.is_published == True,
                Course.published_at.isnot(None)
            )
        ).order_by(
            desc(Course.published_at)
        ).limit(limit).all()
        
        new_course_list = [
            {
                "id": c.id,
                "title": c.title,
                "thumbnail_url": c.thumbnail_url,
                "difficulty_level": c.difficulty_level,
                "duration_hours": c.duration_hours,
                "average_rating": c.average_rating
            }
            for c in new_courses
        ]
        
        return {
            "recommended": recommendations,
            "trending": trending,
            "new": new_course_list
        }
    
    # Browse and Explore Methods
    
    def get_courses_by_category(
        self,
        category_id: int,
        sort_by: str = "popular",
        skip: int = 0,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Get courses in a specific category.
        
        Args:
            category_id: The unique identifier of the category.
            sort_by: Sorting method.
            skip: Number of records to skip.
            limit: Maximum number of records.
            
        Returns:
            Dictionary containing courses and pagination.
        """
        courses, total = self.search_repo.get_courses_by_category(
            category_id, skip, limit, sort_by
        )
        
        return {
            "courses": courses,
            "total_count": total,
            "page": (skip // limit) + 1,
            "page_size": limit
        }
    
    def get_courses_by_tags(
        self,
        tags: List[str],
        match_all: bool = False,
        skip: int = 0,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get courses matching specific tags.
        
        Args:
            tags: List of tag names.
            match_all: If True, require all tags.
            skip: Number of records to skip.
            limit: Maximum number of records.
            
        Returns:
            List of matching courses.
        """
        return self.search_repo.get_courses_by_tags(tags, match_all, skip, limit)
    
    # Category and Tag Methods
    
    def get_all_categories(self) -> List[Dict[str, Any]]:
        """
        Get all course categories with metadata.
        
        Returns:
            List of categories with course counts.
        """
        return self.search_repo.get_all_categories()
    
    def get_popular_tags(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get popular tags across all courses.
        
        Args:
            limit: Maximum number of tags.
            
        Returns:
            List of tags with usage counts.
        """
        return self.search_repo.get_popular_tags(limit)
    
    def get_featured_courses(self, limit: int = 6) -> List[Dict[str, Any]]:
        """
        Get featured courses for homepage.
        
        Args:
            limit: Maximum number of courses.
            
        Returns:
            List of featured courses.
        """
        from ..models import Course
        courses = self.db.query(Course).filter(
            and_(
                Course.is_published == True,
                Course.is_featured == True
            )
        ).limit(limit).all()
        
        return [
            {
                "id": c.id,
                "title": c.title,
                "short_description": c.short_description,
                "thumbnail_url": c.thumbnail_url,
                "difficulty_level": c.difficulty_level,
                "duration_hours": c.duration_hours,
                "average_rating": c.average_rating,
                "price": c.price,
                "currency": c.currency
            }
            for c in courses
        ]
    
    def get_free_courses(
        self,
        skip: int = 0,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Get all free courses.
        
        Args:
            skip: Number of records to skip.
            limit: Maximum number of records.
            
        Returns:
            Dictionary containing free courses.
        """
        from ..schemas.course_schemas import CourseSearchParams
        
        params = CourseSearchParams(is_free=True)
        courses, total = self.search_repo.search_courses(params, skip, limit)
        
        return {
            "courses": courses,
            "total_count": total
        }
    
    # Advanced Search Methods
    
    def advanced_course_search(
        self,
        query: Optional[str] = None,
        category_ids: Optional[List[int]] = None,
        difficulty_levels: Optional[List[str]] = None,
        languages: Optional[List[str]] = None,
        min_rating: Optional[float] = None,
        max_duration_hours: Optional[float] = None,
        is_free: Optional[bool] = None,
        tags: Optional[List[str]] = None,
        sort_by: str = "relevance",
        sort_order: str = "desc",
        skip: int = 0,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Advanced course search with multiple filters.
        
        Args:
            query: Optional search query.
            category_ids: List of category IDs.
            difficulty_levels: List of difficulty levels.
            languages: List of languages.
            min_rating: Minimum rating filter.
            max_duration_hours: Maximum duration filter.
            is_free: Free courses only filter.
            tags: List of tags.
            sort_by: Sort field.
            sort_order: Sort direction.
            skip: Records to skip.
            limit: Maximum records.
            
        Returns:
            Dictionary containing search results.
        """
        from ..schemas.course_schemas import CourseSearchParams
        
        params = CourseSearchParams(
            query=query,
            category_ids=category_ids,
            difficulty_levels=difficulty_levels,
            languages=languages,
            min_rating=min_rating,
            max_duration_hours=max_duration_hours,
            is_free=is_free,
            tags=tags,
            sort_by=sort_by,
            sort_order=sort_order
        )
        
        return self.search_courses(params, skip, limit)
    
    # Quick Access Methods
    
    def get_continue_learning(
        self,
        learner_id: int,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get courses to continue learning.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of courses.
            
        Returns:
            List of courses with progress information.
        """
        in_progress = self.progress_repo.get_in_progress_courses(learner_id)
        return in_progress[:limit]
    
    def get_new_releases(
        self,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get newly published courses.
        
        Args:
            limit: Maximum number of courses.
            
        Returns:
            List of new courses.
        """
        from ..models import Course
        courses = self.db.query(Course).filter(
            and_(
                Course.is_published == True,
                Course.published_at.isnot(None)
            )
        ).order_by(
            desc(Course.published_at)
        ).limit(limit).all()
        
        return [
            {
                "id": c.id,
                "title": c.title,
                "thumbnail_url": c.thumbnail_url,
                "instructor_id": c.instructor_id,
                "difficulty_level": c.difficulty_level,
                "published_at": c.published_at
            }
            for c in courses
        ]
