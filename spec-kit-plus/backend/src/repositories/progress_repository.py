"""
Progress Repository Module

This module provides data access operations for learner progress tracking,
including course completion, module progress, and achievement-related queries
for the Course Companion FTE application.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc
from datetime import datetime
from ..models import Progress, Learner, Course, CourseModule, CourseLesson
from ..schemas.progress_schemas import ProgressCreateSchema, ProgressUpdateSchema


class ProgressRepository:
    """
    Repository class for managing Progress data access operations.
    
    This class encapsulates all database operations related to learner progress,
    providing methods to track and query course completion status, module progress,
    and learning streaks for the Course Companion FTE application.
    """
    
    def __init__(self, db: Session):
        """
        Initialize the ProgressRepository with a database session.
        
        Args:
            db: SQLAlchemy database session for operations.
        """
        self.db = db
    
    def create(self, progress_data: ProgressCreateSchema) -> Progress:
        """
        Create a new progress record in the database.
        
        Args:
            progress_data: Schema containing progress creation data.
            
        Returns:
            The created Progress instance.
        """
        progress = Progress(
            learner_id=progress_data.learner_id,
            course_id=progress_data.course_id,
            module_id=progress_data.module_id,
            lesson_id=progress_data.lesson_id,
            status=progress_data.status,
            progress_percentage=progress_data.progress_percentage,
            time_spent_seconds=progress_data.time_spent_seconds,
            last_position=progress_data.last_position,
            started_at=progress_data.started_at or datetime.utcnow(),
            completed_at=progress_data.completed_at,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.db.add(progress)
        self.db.commit()
        self.db.refresh(progress)
        return progress
    
    def get_by_id(self, progress_id: int) -> Optional[Progress]:
        """
        Retrieve a progress record by its unique identifier.
        
        Args:
            progress_id: The unique identifier of the progress record.
            
        Returns:
            The Progress instance if found, None otherwise.
        """
        return self.db.query(Progress).filter(Progress.id == progress_id).first()
    
    def get_by_learner_and_course(
        self, 
        learner_id: int, 
        course_id: int
    ) -> Optional[Progress]:
        """
        Retrieve the overall progress for a learner in a specific course.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: The unique identifier of the course.
            
 Returns:
            The Progress instance if found, None otherwise.
        """
        return self.db.query(Progress).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.course_id == course_id,
                Progress.module_id.is_(None),
                Progress.lesson_id.is_(None)
            )
        ).first()
    
    def get_by_learner_course_module(
        self, 
        learner_id: int, 
        course_id: int, 
        module_id: int
    ) -> Optional[Progress]:
        """
        Retrieve the progress for a learner in a specific module.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: The unique identifier of the course.
            module_id: The unique identifier of the module.
            
        Returns:
            The Progress instance if found, None otherwise.
        """
        return self.db.query(Progress).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.course_id == course_id,
                Progress.module_id == module_id,
                Progress.lesson_id.is_(None)
            )
        ).first()
    
    def get_by_learner_lesson(
        self, 
        learner_id: int, 
        lesson_id: int
    ) -> Optional[Progress]:
        """
        Retrieve the progress for a learner in a specific lesson.
        
        Args:
            learner_id: The unique identifier of the learner.
            lesson_id: The unique identifier of the lesson.
            
        Returns:
            The Progress instance if found, None otherwise.
        """
        return self.db.query(Progress).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.lesson_id == lesson_id
            )
        ).first()
    
    def get_all_by_learner(
        self, 
        learner_id: int, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Progress]:
        """
        Retrieve all progress records for a specific learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of Progress instances.
        """
        return self.db.query(Progress).filter(
            Progress.learner_id == learner_id
        ).offset(skip).limit(limit).all()
    
    def get_all_by_course(
        self, 
        course_id: int, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Progress]:
        """
        Retrieve all progress records for a specific course.
        
        Args:
            course_id: The unique identifier of the course.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of Progress instances.
        """
        return self.db.query(Progress).filter(
            Progress.course_id == course_id
        ).offset(skip).limit(limit).all()
    
    def update(
        self, 
        progress_id: int, 
        progress_data: ProgressUpdateSchema
    ) -> Optional[Progress]:
        """
        Update an existing progress record.
        
        Args:
            progress_id: The unique identifier of the progress record.
            progress_data: Schema containing the update data.
            
        Returns:
            The updated Progress instance if found, None otherwise.
        """
        progress = self.get_by_id(progress_id)
        if not progress:
            return None
        
        update_data = progress_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(progress, field, value)
        
        progress.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(progress)
        return progress
    
    def update_lesson_progress(
        self,
        learner_id: int,
        lesson_id: int,
        progress_percentage: int,
        time_spent_seconds: int,
        last_position: Optional[str] = None
    ) -> Optional[Progress]:
        """
        Update or create progress for a specific lesson.
        
        Args:
            learner_id: The unique identifier of the learner.
            lesson_id: The unique identifier of the lesson.
            progress_percentage: The new progress percentage.
            time_spent_seconds: Additional time spent on the lesson.
            last_position: The last position in the lesson content.
            
        Returns:
            The updated or created Progress instance.
        """
        progress = self.get_by_learner_lesson(learner_id, lesson_id)
        
        if progress:
            progress.progress_percentage = progress_percentage
            progress.time_spent_seconds = (
                progress.time_spent_seconds + time_spent_seconds
            )
            if last_position:
                progress.last_position = last_position
            if progress_percentage >= 100:
                progress.status = "completed"
                if not progress.completed_at:
                    progress.completed_at = datetime.utcnow()
            elif progress_percentage > 0 and progress.status == "not_started":
                progress.status = "in_progress"
                if not progress.started_at:
                    progress.started_at = datetime.utcnow()
            progress.updated_at = datetime.utcnow()
        else:
            progress = Progress(
                learner_id=learner_id,
                lesson_id=lesson_id,
                status="in_progress" if progress_percentage > 0 else "not_started",
                progress_percentage=progress_percentage,
                time_spent_seconds=time_spent_seconds,
                last_position=last_position,
                started_at=datetime.utcnow() if progress_percentage > 0 else None,
                completed_at=datetime.utcnow() if progress_percentage >= 100 else None,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            self.db.add(progress)
        
        self.db.commit()
        self.db.refresh(progress)
        return progress
    
    def mark_lesson_complete(
        self, 
        learner_id: int, 
        lesson_id: int
    ) -> Optional[Progress]:
        """
        Mark a lesson as completed for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            lesson_id: The unique identifier of the lesson.
            
        Returns:
            The updated Progress instance if found, None otherwise.
        """
        progress = self.get_by_learner_lesson(learner_id, lesson_id)
        if not progress:
            return None
        
        progress.status = "completed"
        progress.progress_percentage = 100
        progress.completed_at = datetime.utcnow()
        progress.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(progress)
        return progress
    
    def mark_module_complete(
        self,
        learner_id: int,
        course_id: int,
        module_id: int
    ) -> Optional[Progress]:
        """
        Mark a module as completed for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: The unique identifier of the course.
            module_id: The unique identifier of the module.
            
        Returns:
            The updated Progress instance if found, None otherwise.
        """
        progress = self.get_by_learner_course_module(
            learner_id, course_id, module_id
        )
        if not progress:
            return None
        
        progress.status = "completed"
        progress.progress_percentage = 100
        progress.completed_at = datetime.utcnow()
        progress.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(progress)
        return progress
    
    def get_course_completion_percentage(
        self, 
        learner_id: int, 
        course_id: int
    ) -> float:
        """
        Calculate the overall completion percentage for a learner in a course.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: The unique identifier of the course.
            
        Returns:
            The completion percentage (0-100).
        """
        # Get all lessons in the course
        total_lessons = self.db.query(CourseLesson).filter(
            CourseLesson.module_id.in_(
                self.db.query(CourseModule.id).filter(
                    CourseModule.course_id == course_id
                )
            )
        ).count()
        
        if total_lessons == 0:
            return 0.0
        
        # Get completed lessons
        completed_lessons = self.db.query(Progress).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.course_id == course_id,
                Progress.lesson_id.isnot(None),
                Progress.status == "completed"
            )
        ).count()
        
        return round((completed_lessons / total_lessons) * 100, 2)
    
    def get_in_progress_courses(self, learner_id: int) -> List[Dict[str, Any]]:
        """
        Get all courses that a learner has started but not completed.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            List of course progress dictionaries with course details.
        """
        in_progress = self.db.query(
            Progress.course_id,
            Course.title.label("course_title"),
            Course.description.label("course_description"),
            Course.thumbnail_url.label("course_thumbnail"),
            func.max(Progress.progress_percentage).label("progress_percentage"),
            func.max(Progress.updated_at).label("last_activity")
        ).join(
            Course, Progress.course_id == Course.id
        ).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.status == "in_progress",
                Progress.course_id.isnot(None)
            )
        ).group_by(
            Progress.course_id, Course.title, Course.description, Course.thumbnail_url
        ).all()
        
        return [
            {
                "course_id": row.course_id,
                "course_title": row.course_title,
                "course_description": row.course_description,
                "course_thumbnail": row.course_thumbnail,
                "progress_percentage": row.progress_percentage,
                "last_activity": row.last_activity
            }
            for row in in_progress
        ]
    
    def get_completed_courses(self, learner_id: int) -> List[Dict[str, Any]]:
        """
        Get all courses that a learner has completed.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            List of course dictionaries with completion details.
        """
        completed = self.db.query(
            Progress.course_id,
            Course.title.label("course_title"),
            Course.description.label("course_description"),
            Course.thumbnail_url.label("course_thumbnail"),
            func.max(Progress.completed_at).label("completed_at"),
            func.sum(Progress.time_spent_seconds).label("total_time_spent")
        ).join(
            Course, Progress.course_id == Course.id
        ).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.status == "completed",
                Progress.course_id.isnot(None)
            )
        ).group_by(
            Progress.course_id, Course.title, Course.description, Course.thumbnail_url
        ).order_by(
            desc(func.max(Progress.completed_at))
        ).all()
        
        return [
            {
                "course_id": row.course_id,
                "course_title": row.course_title,
                "course_description": row.course_description,
                "course_thumbnail": row.course_thumbnail,
                "completed_at": row.completed_at,
                "total_time_spent_seconds": row.total_time_spent
            }
            for row in completed
        ]
    
    def get_recent_activity(
        self, 
        learner_id: int, 
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get the most recent learning activity for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of activities to return.
            
        Returns:
            List of recent activity dictionaries.
        """
        recent_progress = self.db.query(
            Progress
        ).filter(
            and_(
                Progress.learner_id == learner_id,
                Progress.lesson_id.isnot(None)
            )
        ).order_by(
            desc(Progress.updated_at)
        ).limit(limit).all()
        
        activities = []
        for progress in recent_progress:
            lesson = self.db.query(CourseLesson).filter(
                CourseLesson.id == progress.lesson_id
            ).first()
            
            if lesson:
                module = self.db.query(CourseModule).filter(
                    CourseModule.id == lesson.module_id
                ).first()
                
                course = self.db.query(Course).filter(
                    Course.id == progress.course_id
                ).first()
                
                activities.append({
                    "lesson_id": progress.lesson_id,
                    "lesson_title": lesson.title,
                    "module_id": module.id if module else None,
                    "module_title": module.title if module else None,
                    "course_id": course.id if course else None,
                    "course_title": course.title if course else None,
                    "progress_percentage": progress.progress_percentage,
                    "status": progress.status,
                    "activity_time": progress.updated_at
                })
        
        return activities
    
    def get_total_learning_time(self, learner_id: int) -> int:
        """
        Get the total learning time in seconds for a learner across all courses.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Total time spent learning in seconds.
        """
        result = self.db.query(
            func.sum(Progress.time_spent_seconds)
        ).filter(
            Progress.learner_id == learner_id
        ).scalar()
        
        return result or 0
    
    def delete(self, progress_id: int) -> bool:
        """
        Delete a progress record.
        
        Args:
            progress_id: The unique identifier of the progress record.
            
        Returns:
            True if deletion was successful, False if not found.
        """
        progress = self.get_by_id(progress_id)
        if not progress:
            return False
        
        self.db.delete(progress)
        self.db.commit()
        return True
    
    def delete_by_learner(self, learner_id: int) -> int:
        """
        Delete all progress records for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Number of records deleted.
        """
        deleted_count = self.db.query(Progress).filter(
            Progress.learner_id == learner_id
        ).delete()
        self.db.commit()
        return deleted_count
