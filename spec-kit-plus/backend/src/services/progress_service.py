"""
Progress Service Module

This module provides business logic for progress tracking operations,
including course completion, module progress, learning streaks,
and performance analytics for the Course Companion FTE application.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from sqlalchemy import and_, func

from ..repositories import ProgressRepository, CourseRepository, AchievementRepository
from ..schemas.progress_schemas import (
    ProgressCreateSchema, ProgressUpdateSchema, ProgressFilterSchema
)


class ProgressService:
    """
    Service class for managing progress tracking business logic.
    
    This class encapsulates all business operations related to learner progress,
    including course completion tracking, module progress, learning analytics,
    and coordination with the achievement system for the Course Companion FTE application.
    """
    
    def __init__(self, db: Session):
        """
        Initialize the ProgressService with dependencies.
        
        Args:
            db: SQLAlchemy database session.
        """
        self.db = db
        self.progress_repo = ProgressRepository(db)
        self.course_repo = CourseRepository(db)
        self.achievement_repo = AchievementRepository(db)
    
    # Progress Tracking Methods
    
    def start_course(
        self,
        learner_id: int,
        course_id: int
    ) -> Dict[str, Any]:
        """
        Start a new course for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: The unique identifier of the course.
            
        Returns:
            Dictionary containing course progress information.
        """
        # Check if already started
        existing = self.progress_repo.get_by_learner_and_course(learner_id, course_id)
        if existing:
            return {
                "success": True,
                "message": "Course already started",
                "progress": existing
            }
        
        # Create course progress
        from ..schemas.progress_schemas import ProgressCreateSchema
        progress_data = ProgressCreateSchema(
            learner_id=learner_id,
            course_id=course_id,
            status="in_progress",
            progress_percentage=0
        )
        
        progress = self.progress_repo.create(progress_data)
        
        # Check for achievements
        self._check_achievements(learner_id, "course_started", {"course_id": course_id})
        
        return {
            "success": True,
            "message": "Course started successfully",
            "progress": progress
        }
    
    def update_lesson_progress(
        self,
        learner_id: int,
        lesson_id: int,
        progress_percentage: int,
        time_spent_seconds: int,
        last_position: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Update progress for a specific lesson.
        
        Args:
            learner_id: The unique identifier of the learner.
            lesson_id: The unique identifier of the lesson.
            progress_percentage: Current progress percentage (0-100).
            time_spent_seconds: Time spent on this update.
            last_position: Current position in lesson content.
            
        Returns:
            Dictionary containing updated progress.
        """
        progress = self.progress_repo.update_lesson_progress(
            learner_id, lesson_id, progress_percentage, 
            time_spent_seconds, last_position
        )
        
        if not progress:
            return {"success": False, "error": "Failed to update progress"}
        
        # Check if lesson just completed
        if progress_percentage >= 100 and progress.status == "completed":
            self._check_achievements(
                learner_id, "lesson_completed", 
                {"lesson_id": lesson_id, "course_id": progress.course_id}
            )
            
            # Check if this completes a module
            self._check_module_completion(
                learner_id, 
                progress.course_id, 
                progress.module_id
            )
        
        return {
            "success": True,
            "progress": progress
        }
    
    def complete_lesson(
        self,
        learner_id: int,
        lesson_id: int
    ) -> Dict[str, Any]:
        """
        Mark a lesson as completed.
        
        Args:
            learner_id: The unique identifier of the learner.
            lesson_id: The unique identifier of the lesson.
            
        Returns:
            Dictionary containing completion result.
        """
        progress = self.progress_repo.mark_lesson_complete(learner_id, lesson_id)
        
        if not progress:
            return {"success": False, "error": "Lesson progress not found"}
        
        # Check for achievements
        self._check_achievements(
            learner_id, "lesson_completed",
            {"lesson_id": lesson_id, "course_id": progress.course_id}
        )
        
        # Check module completion
        if progress.module_id:
            self._check_module_completion(
                learner_id,
                progress.course_id,
                progress.module_id
            )
        
        return {
            "success": True,
            "message": "Lesson completed successfully",
            "progress": progress
        }
    
    def _check_module_completion(
        self,
        learner_id: int,
        course_id: int,
        module_id: int
    ) -> None:
        """
        Check and update module completion status.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: The unique identifier of the course.
            module_id: The unique identifier of the module.
        """
        from ..models import CourseLesson, CourseModule
        
        # Get all lessons in the module
        total_lessons = self.db.query(CourseLesson).filter(
            CourseLesson.module_id == module_id
        ).count()
        
        if total_lessons == 0:
            return
        
        # Get completed lessons in this module
        completed_lessons = self.db.query(func.count(Progress.id)).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.course_id == course_id,
                Progress.module_id == module_id,
                Progress.status == "completed"
            )
        ).scalar()
        
        # If all lessons completed, mark module as complete
        if completed_lessons >= total_lessons:
            self.progress_repo.mark_module_complete(
                learner_id, course_id, module_id
            )
            
            # Check for achievements
            self._check_achievements(
                learner_id, "module_completed",
                {"module_id": module_id, "course_id": course_id}
            )
            
            # Check course completion
            self._check_course_completion(learner_id, course_id)
    
    def _check_course_completion(
        self,
        learner_id: int,
        course_id: int
    ) -> None:
        """
        Check and update course completion status.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: The unique identifier of the course.
        """
        # Get overall course completion percentage
        completion = self.progress_repo.get_course_completion_percentage(
            learner_id, course_id
        )
        
        if completion >= 100:
            # Update course-level progress
            course_progress = self.progress_repo.get_by_learner_and_course(
                learner_id, course_id
            )
            
            if course_progress:
                from ..schemas.progress_schemas import ProgressUpdateSchema
                update_data = ProgressUpdateSchema(
                    status="completed",
                    progress_percentage=100
                )
                self.progress_repo.update(course_progress.id, update_data)
            
            # Check for achievements
            self._check_achievements(
                learner_id, "course_completed",
                {"course_id": course_id}
            )
    
    # Progress Query Methods
    
    def get_course_progress(
        self,
        learner_id: int,
        course_id: int
    ) -> Dict[str, Any]:
        """
        Get detailed progress for a specific course.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: The unique identifier of the course.
            
        Returns:
            Dictionary containing course progress details.
        """
        course = self.course_repo.get_by_id(course_id)
        if not course:
            return {"error": "Course not found"}
        
        # Get course-level progress
        course_progress = self.progress_repo.get_by_learner_and_course(
            learner_id, course_id
        )
        
        # Get module progress
        from ..models import CourseModule
        modules = self.db.query(CourseModule).filter(
            CourseModule.course_id == course_id
        ).order_by(CourseModule.order).all()
        
        module_progress_list = []
        for module in modules:
            module_progress = self.progress_repo.get_by_learner_course_module(
                learner_id, course_id, module.id
            )
            
            # Get lesson progress for this module
            from ..models import CourseLesson
            lessons = self.db.query(CourseLesson).filter(
                CourseLesson.module_id == module.id
            ).order_by(CourseLesson.order).all()
            
            lesson_progress_list = []
            for lesson in lessons:
                lesson_progress = self.progress_repo.get_by_learner_lesson(
                    learner_id, lesson.id
                )
                lesson_progress_list.append({
                    "lesson_id": lesson.id,
                    "title": lesson.title,
                    "lesson_type": lesson.lesson_type,
                    "duration_minutes": lesson.duration_minutes,
                    "progress": lesson_progress.progress_percentage if lesson_progress else 0,
                    "status": lesson_progress.status if lesson_progress else "not_started"
                })
            
            module_progress_list.append({
                "module_id": module.id,
                "title": module.title,
                "description": module.description,
                "lesson_count": len(lessons),
                "progress": module_progress.progress_percentage if module_progress else 0,
                "status": module_progress.status if module_progress else "not_started",
                "lessons": lesson_progress_list
            })
        
        return {
            "course_id": course_id,
            "course_title": course.title,
            "overall_progress": course_progress.progress_percentage if course_progress else 0,
            "status": course_progress.status if course_progress else "not_started",
            "started_at": course_progress.started_at if course_progress else None,
            "completed_at": course_progress.completed_at if course_progress else None,
            "modules": module_progress_list
        }
    
    def get_learner_progress_overview(
        self,
        learner_id: int
    ) -> Dict[str, Any]:
        """
        Get a comprehensive overview of learner progress.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing progress overview.
        """
        in_progress = self.progress_repo.get_in_progress_courses(learner_id)
        completed = self.progress_repo.get_completed_courses(learner_id)
        total_time = self.progress_repo.get_total_learning_time(learner_id)
        recent_activity = self.progress_repo.get_recent_activity(learner_id, limit=10)
        
        return {
            "courses_in_progress": len(in_progress),
            "courses_completed": len(completed),
            "total_learning_time_seconds": total_time,
            "total_learning_time_hours": round(total_time / 3600, 2),
            "in_progress_courses": in_progress,
            "completed_courses": completed,
            "recent_activity": recent_activity
        }
    
    def get_in_progress_courses(
        self,
        learner_id: int,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get courses the learner is currently taking.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of courses.
            
        Returns:
            List of in-progress courses.
        """
        return self.progress_repo.get_in_progress_courses(learner_id)[:limit]
    
    def get_completed_courses(
        self,
        learner_id: int,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get courses the learner has completed.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of courses.
            
        Returns:
            List of completed courses.
        """
        return self.progress_repo.get_completed_courses(learner_id)[:limit]
    
    def get_recent_activity(
        self,
        learner_id: int,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get recent learning activity.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of activities.
            
        Returns:
            List of recent activities.
        """
        return self.progress_repo.get_recent_activity(learner_id, limit)
    
    # Statistics and Analytics Methods
    
    def get_learning_statistics(self, learner_id: int) -> Dict[str, Any]:
        """
        Get detailed learning statistics.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing learning statistics.
        """
        total_time = self.progress_repo.get_total_learning_time(learner_id)
        completed_courses = self.progress_repo.get_completed_courses(learner_id)
        in_progress = self.progress_repo.get_in_progress_courses(learner_id)
        
        # Calculate average course completion time
        completion_times = []
        for course in completed_courses:
            if course.get("completed_at"):
                course_progress = self.progress_repo.get_by_learner_and_course(
                    learner_id, course["course_id"]
                )
                if course_progress and course_progress.started_at:
                    duration = (course["completed_at"] - course_progress.started_at).days
                    if duration > 0:
                        completion_times.append(duration)
        
        avg_completion_days = (
            sum(completion_times) / len(completion_times) 
            if completion_times else 0
        )
        
        return {
            "total_learning_time_seconds": total_time,
            "total_learning_time_hours": round(total_time / 3600, 2),
            "total_learning_time_readable": self._format_duration(total_time),
            "courses_completed": len(completed_courses),
            "courses_in_progress": len(in_progress),
            "average_course_completion_days": round(avg_completion_days, 1),
            "completion_rate": self._calculate_completion_rate(learner_id)
        }
    
    def _format_duration(self, seconds: int) -> str:
        """
        Format duration in seconds to human-readable string.
        
        Args:
            seconds: Duration in seconds.
            
        Returns:
            Formatted duration string.
        """
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        
        if hours > 0:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"
    
    def _calculate_completion_rate(self, learner_id: int) -> float:
        """
        Calculate the percentage of started courses that are completed.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Completion rate percentage (0-100).
        """
        in_progress = self.progress_repo.get_in_progress_courses(learner_id)
        completed = self.progress_repo.get_completed_courses(learner_id)
        
        total_started = len(in_progress) + len(completed)
        if total_started == 0:
            return 0.0
        
        return round(len(completed) / total_started * 100, 2)
    
    # Achievement Checking
    
    def _check_achievements(
        self,
        learner_id: int,
        event_type: str,
        event_data: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Check and award achievements based on progress events.
        
        Args:
            learner_id: The unique identifier of the learner.
            event_type: Type of event.
            event_data: Additional event data.
            
        Returns:
            List of awarded achievements.
        """
        return self.achievement_repo.check_and_award_achievements(
            learner_id, event_type, event_data
        )
    
    # Reset and Utility Methods
    
    def reset_course_progress(
        self,
        learner_id: int,
        course_id: int
    ) -> Dict[str, Any]:
        """
        Reset progress for a course.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: The unique identifier of the course.
            
        Returns:
            Dictionary containing reset result.
        """
        # Get all progress records for this course
        progress_records = self.db.query(Progress).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.course_id == course_id
            )
        ).all()
        
        deleted_count = 0
        for record in progress_records:
            self.db.delete(record)
            deleted_count += 1
        
        self.db.commit()
        
        return {
            "success": True,
            "message": f"Reset {deleted_count} progress records"
        }
    
    def get_learning_streak(
        self,
        learner_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Calculate learning streak for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            days: Number of days to analyze.
            
        Returns:
            Dictionary containing streak information.
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Get unique activity dates
        activity_dates = self.db.query(
            func.date(Progress.updated_at)
        ).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.updated_at >= cutoff_date
            )
        ).distinct().all()
        
        activity_date_set = set(d[0] for d in activity_dates)
        
        # Calculate current streak
        current_streak = 0
        check_date = datetime.utcnow().date()
        
        while True:
            check_date = check_date - timedelta(days=1)
            if check_date in activity_date_set:
                current_streak += 1
            else:
                break
        
        # Check if studied today
        today = datetime.utcnow().date()
        studied_today = today in activity_date_set
        
        return {
            "current_streak": current_streak,
            "studied_today": studied_today,
            "active_days": len(activity_date_set),
            "total_days_analyzed": days
        }
