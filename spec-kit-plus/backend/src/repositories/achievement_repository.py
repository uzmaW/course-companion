"""
Achievement Repository Module

This module provides data access operations for achievements and gamification data,
including achievement definitions, learner progress toward achievements,
and badge management for the Course Companion FTE application.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc
from datetime import datetime
from ..models import (
    Achievement, LearnerAchievement, Learner, Course, 
    Progress, QuizAttempt
)
from ..schemas.achievement_schemas import (
    AchievementCreateSchema, AchievementUpdateSchema,
    LearnerAchievementGrantSchema
)


class AchievementRepository:
    """
    Repository class for managing Achievement data access operations.
    
    This class encapsulates all database operations related to achievements,
    providing methods for achievement management, progress tracking,
    and badge award processing for the Course Companion FTE application.
    """
    
    def __init__(self, db: Session):
        """
        Initialize the AchievementRepository with a database session.
        
        Args:
            db: SQLAlchemy database session for operations.
        """
        self.db = db
    
    # Achievement Definition Methods
    
    def create_achievement(
        self, 
        achievement_data: AchievementCreateSchema
    ) -> Achievement:
        """
        Create a new achievement definition.
        
        Args:
            achievement_data: Schema containing achievement creation data.
            
        Returns:
            The created Achievement instance.
        """
        achievement = Achievement(
            name=achievement_data.name,
            description=achievement_data.description,
            achievement_type=achievement_data.achievement_type,
            icon_url=achievement_data.icon_url,
            category=achievement_data.category,
            tier=achievement_data.tier,
            points_value=achievement_data.points_value,
            criteria_type=achievement_data.criteria_type,
            criteria_value=achievement_data.criteria_value,
            course_id=achievement_data.course_id,
            is_active=achievement_data.is_active if hasattr(achievement_data, 'is_active') else True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.db.add(achievement)
        self.db.commit()
        self.db.refresh(achievement)
        return achievement
    
    def get_achievement_by_id(self, achievement_id: int) -> Optional[Achievement]:
        """
        Retrieve an achievement by its unique identifier.
        
        Args:
            achievement_id: The unique identifier of the achievement.
            
        Returns:
            The Achievement instance if found, None otherwise.
        """
        return self.db.query(Achievement).filter(
            Achievement.id == achievement_id
        ).first()
    
    def get_achievement_by_name(self, name: str) -> Optional[Achievement]:
        """
        Retrieve an achievement by its name.
        
        Args:
            name: The name of the achievement.
            
        Returns:
            The Achievement instance if found, None otherwise.
        """
        return self.db.query(Achievement).filter(
            Achievement.name == name
        ).first()
    
    def get_all_achievements(
        self,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        achievement_type: Optional[str] = None,
        tier: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[Achievement]:
        """
        Retrieve all achievements with optional filtering.
        
        Args:
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            category: Optional category filter.
            achievement_type: Optional type filter.
            tier: Optional tier filter.
            is_active: Optional active status filter.
            
        Returns:
            List of Achievement instances.
        """
        query = self.db.query(Achievement)
        
        if category:
            query = query.filter(Achievement.category == category)
        if achievement_type:
            query = query.filter(Achievement.achievement_type == achievement_type)
        if tier:
            query = query.filter(Achievement.tier == tier)
        if is_active is not None:
            query = query.filter(Achievement.is_active == is_active)
        
        return query.order_by(
            Achievement.tier.asc(), Achievement.points_value.asc()
        ).offset(skip).limit(limit).all()
    
    def get_categories(self) -> List[str]:
        """
        Get all unique achievement categories.
        
        Returns:
            List of unique category names.
        """
        results = self.db.query(Achievement.category).distinct().all()
        return [r[0] for r in results if r[0]]
    
    def update_achievement(
        self,
        achievement_id: int,
        achievement_data: AchievementUpdateSchema
    ) -> Optional[Achievement]:
        """
        Update an existing achievement.
        
        Args:
            achievement_id: The unique identifier of the achievement.
            achievement_data: Schema containing update data.
            
        Returns:
            The updated Achievement instance if found, None otherwise.
        """
        achievement = self.get_achievement_by_id(achievement_id)
        if not achievement:
            return None
        
        update_data = achievement_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(achievement, field, value)
        
        achievement.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(achievement)
        return achievement
    
    def delete_achievement(self, achievement_id: int) -> bool:
        """
        Delete an achievement definition.
        
        Args:
            achievement_id: The unique identifier of the achievement.
            
        Returns:
            True if deletion was successful, False if not found.
        """
        achievement = self.get_achievement_by_id(achievement_id)
        if not achievement:
            return False
        
        self.db.delete(achievement)
        self.db.commit()
        return True
    
    # Learner Achievement Methods
    
    def award_achievement(
        self,
        learner_id: int,
        achievement_id: int,
        source_type: Optional[str] = None,
        source_id: Optional[int] = None
    ) -> Optional[LearnerAchievement]:
        """
        Award an achievement to a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            achievement_id: The unique identifier of the achievement.
            source_type: Optional source of the award.
            source_id: Optional source identifier.
            
        Returns:
            The created LearnerAchievement instance if successful.
        """
        # Check if already awarded
        existing = self.db.query(LearnerAchievement).filter(
            and_(
                LearnerAchievement.learner_id == learner_id,
                LearnerAchievement.achievement_id == achievement_id
            )
        ).first()
        
        if existing:
            return existing
        
        learner_achievement = LearnerAchievement(
            learner_id=learner_id,
            achievement_id=achievement_id,
            source_type=source_type,
            source_id=source_id,
            awarded_at=datetime.utcnow(),
            created_at=datetime.utcnow()
        )
        self.db.add(learner_achievement)
        self.db.commit()
        self.db.refresh(learner_achievement)
        return learner_achievement
    
    def get_learner_achievements(
        self,
        learner_id: int,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        tier: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get all achievements earned by a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            category: Optional category filter.
            tier: Optional tier filter.
            
        Returns:
            List of achievement dictionaries with details.
        """
        query = self.db.query(LearnerAchievement).join(
            Achievement
        ).filter(
            LearnerAchievement.learner_id == learner_id
        )
        
        if category:
            query = query.filter(Achievement.category == category)
        if tier:
            query = query.filter(Achievement.tier == tier)
        
        results = query.order_by(
            desc(LearnerAchievement.awarded_at)
        ).offset(skip).limit(limit).all()
        
        return [
            {
                "id": la.id,
                "achievement_id": la.achievement_id,
                "name": la.achievement.name,
                "description": la.achievement.description,
                "achievement_type": la.achievement.achievement_type,
                "category": la.achievement.category,
                "tier": la.achievement.tier,
                "icon_url": la.achievement.icon_url,
                "points_value": la.achievement.points_value,
                "awarded_at": la.awarded_at,
                "source_type": la.source_type,
                "source_id": la.source_id
            }
            for la in results
        ]
    
    def get_achievement_count(self, learner_id: int) -> int:
        """
        Get the total number of achievements earned by a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Total count of achievements.
        """
        return self.db.query(LearnerAchievement).filter(
            LearnerAchievement.learner_id == learner_id
        ).count()
    
    def get_achievements_by_tier(
        self,
        learner_id: int,
        tier: str
    ) -> List[Dict[str, Any]]:
        """
        Get all achievements of a specific tier earned by a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            tier: The tier to filter by.
            
        Returns:
            List of achievement dictionaries.
        """
        results = self.db.query(LearnerAchievement).join(
            Achievement
        ).filter(
            and_(
                LearnerAchievement.learner_id == learner_id,
                Achievement.tier == tier
            )
        ).all()
        
        return [
            {
                "id": la.id,
                "achievement_id": la.achievement_id,
                "name": la.achievement.name,
                "description": la.achievement.description,
                "icon_url": la.achievement.icon_url,
                "awarded_at": la.awarded_at
            }
            for la in results
        ]
    
    def has_achievement(
        self,
        learner_id: int,
        achievement_id: int
    ) -> bool:
        """
        Check if a learner has earned a specific achievement.
        
        Args:
            learner_id: The unique identifier of the learner.
            achievement_id: The unique identifier of the achievement.
            
        Returns:
            True if the learner has the achievement, False otherwise.
        """
        return self.db.query(LearnerAchievement).filter(
            and_(
                LearnerAchievement.learner_id == learner_id,
                LearnerAchievement.achievement_id == achievement_id
            )
        ).first() is not None
    
    def has_achievement_by_name(
        self,
        learner_id: int,
        achievement_name: str
    ) -> bool:
        """
        Check if a learner has earned an achievement by name.
        
        Args:
            learner_id: The unique identifier of the learner.
            achievement_name: The name of the achievement.
            
        Returns:
            True if the learner has the achievement, False otherwise.
        """
        achievement = self.get_achievement_by_name(achievement_name)
        if not achievement:
            return False
        
        return self.has_achievement(learner_id, achievement.id)
    
    def get_recent_achievements(
        self,
        learner_id: int,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get the most recent achievements earned by a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of achievements to return.
            
        Returns:
            List of recent achievement dictionaries.
        """
        results = self.db.query(LearnerAchievement).join(
            Achievement
        ).filter(
            LearnerAchievement.learner_id == learner_id
        ).order_by(
            desc(LearnerAchievement.awarded_at)
        ).limit(limit).all()
        
        return [
            {
                "achievement_id": la.achievement_id,
                "name": la.achievement.name,
                "tier": la.achievement.tier,
                "icon_url": la.achievement.icon_url,
                "points_value": la.achievement.points_value,
                "awarded_at": la.awarded_at
            }
            for la in results
        ]
    
    # Points and Gamification Methods
    
    def get_learner_points(self, learner_id: int) -> int:
        """
        Get the total points earned by a learner from achievements.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Total points earned.
        """
        result = self.db.query(
            func.sum(Achievement.points_value)
        ).join(
            LearnerAchievement
        ).filter(
            LearnerAchievement.learner_id == learner_id
        ).scalar()
        
        return result or 0
    
    def get_points_by_category(self, learner_id: int) -> Dict[str, int]:
        """
        Get points earned by category for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary mapping categories to point totals.
        """
        results = self.db.query(
            Achievement.category,
            func.sum(Achievement.points_value)
        ).join(
            LearnerAchievement
        ).filter(
            LearnerAchievement.learner_id == learner_id
        ).group_by(
            Achievement.category
        ).all()
        
        return {row[0] or "Uncategorized": row[1] or 0 for row in results}
    
    def get_points_by_tier(self, learner_id: int) -> Dict[str, int]:
        """
        Get points earned by tier for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary mapping tiers to point totals.
        """
        results = self.db.query(
            Achievement.tier,
            func.sum(Achievement.points_value)
        ).join(
            LearnerAchievement
        ).filter(
            LearnerAchievement.learner_id == learner_id
        ).group_by(
            Achievement.tier
        ).all()
        
        return {row[0]: row[1] or 0 for row in results}
    
    def get_leaderboard_position(
        self,
        learner_id: int
    ) -> Dict[str, Any]:
        """
        Get a learner's position on the points leaderboard.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing leaderboard position and points.
        """
        # Get all learners with their total points
        subquery = self.db.query(
            LearnerAchievement.learner_id,
            func.sum(Achievement.points_value).label("total_points")
        ).join(
            Achievement
        ).group_by(
            LearnerAchievement.learner_id
        ).subquery()
        
        # Get rank using window function or self-join
        higher_count = self.db.query(func.count(subquery.c.learner_id)).filter(
            subquery.c.total_points > self.get_learner_points(learner_id)
        ).scalar()
        
        learner_points = self.get_learner_points(learner_id)
        
        return {
            "position": higher_count + 1,
            "points": learner_points,
            "total_learners": self.db.query(func.count(subquery.c.learner_id)).scalar()
        }
    
    def get_top_learners(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get the top learners by points.
        
        Args:
            limit: Maximum number of learners to return.
            
        Returns:
            List of learner dictionaries with points and rank.
        """
        results = self.db.query(
            LearnerAchievement.learner_id,
            func.sum(Achievement.points_value).label("total_points")
        ).join(
            Achievement
        ).group_by(
            LearnerAchievement.learner_id
        ).order_by(
            desc(func.sum(Achievement.points_value))
        ).limit(limit).all()
        
        return [
            {
                "rank": idx + 1,
                "learner_id": row.learner_id,
                "total_points": row.total_points or 0
            }
            for idx, row in enumerate(results)
        ]
    
    # Progress Toward Achievements
    
    def get_achievement_progress(
        self,
        learner_id: int,
        achievement_id: int
    ) -> Dict[str, Any]:
        """
        Get a learner's progress toward an achievement.
        
        Args:
            learner_id: The unique identifier of the learner.
            achievement_id: The unique identifier of the achievement.
            
        Returns:
            Dictionary containing progress information.
        """
        achievement = self.get_achievement_by_id(achievement_id)
        if not achievement:
            return {}
        
        has_achievement = self.has_achievement(learner_id, achievement_id)
        
        if has_achievement:
            return {
                "achievement_id": achievement_id,
                "name": achievement.name,
                "criteria_type": achievement.criteria_type,
                "criteria_value": achievement.criteria_value,
                "progress": achievement.criteria_value,
                "total_required": achievement.criteria_value,
                "percentage": 100,
                "is_earned": True
            }
        
        # Calculate progress based on criteria type
        current_value = 0
        
        if achievement.criteria_type == "courses_completed":
            from ..repositories.progress_repository import ProgressRepository
            progress_repo = ProgressRepository(self.db)
            courses = progress_repo.get_completed_courses(learner_id)
            current_value = len(courses)
        
        elif achievement.criteria_type == "quizzes_passed":
            result = self.db.query(
                func.count(QuizAttempt.id)
            ).filter(
                and_(
                    QuizAttempt.learner_id == learner_id,
                    QuizAttempt.score_percentage >= 70
                )
            ).scalar()
            current_value = result or 0
        
        elif achievement.criteria_type == "perfect_quizzes":
            result = self.db.query(
                func.count(QuizAttempt.id)
            ).filter(
                and_(
                    QuizAttempt.learner_id == learner_id,
                    QuizAttempt.score_percentage == 100
                )
            ).scalar()
            current_value = result or 0
        
        elif achievement.criteria_type == "total_points":
            current_value = self.get_learner_points(learner_id)
        
        elif achievement.criteria_type == "achievements_earned":
            current_value = self.get_achievement_count(learner_id)
        
        percentage = (
            (current_value / achievement.criteria_value * 100)
            if achievement.criteria_value > 0 else 0
        )
        
        return {
            "achievement_id": achievement_id,
            "name": achievement.name,
            "description": achievement.description,
            "icon_url": achievement.icon_url,
            "tier": achievement.tier,
            "points_value": achievement.points_value,
            "criteria_type": achievement.criteria_type,
            "criteria_value": achievement.criteria_value,
            "progress": min(current_value, achievement.criteria_value),
            "total_required": achievement.criteria_value,
            "percentage": round(min(percentage, 100), 2),
            "is_earned": False
        }
    
    def get_available_achievements(
        self,
        learner_id: int
    ) -> List[Dict[str, Any]]:
        """
        Get all achievements a learner hasn't earned yet with progress.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            List of achievement progress dictionaries.
        """
        earned_ids = self.db.query(LearnerAchievement.achievement_id).filter(
            LearnerAchievement.learner_id == learner_id
        ).all()
        earned_set = set(a[0] for a in earned_ids)
        
        available = self.db.query(Achievement).filter(
            and_(
                Achievement.is_active == True,
                ~Achievement.id.in_(earned_set) if earned_set else True
            )
        ).all()
        
        return [
            self.get_achievement_progress(learner_id, a.id)
            for a in available
        ]
    
    def get_next_achievements(
        self,
        learner_id: int,
        limit: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Get the next achievements a learner is close to earning.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of achievements to return.
            
        Returns:
            List of upcoming achievement dictionaries.
        """
        available = self.get_available_achievements(learner_id)
        
        # Sort by progress percentage descending
        available.sort(key=lambda x: x.get("percentage", 0), reverse=True)
        
        return available[:limit]
