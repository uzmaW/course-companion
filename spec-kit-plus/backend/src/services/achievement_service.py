"""
Achievement Service Module

This module provides business logic for achievement and gamification operations,
including achievement awarding, progress tracking, leaderboard management,
and reward distribution for the Course Companion FTE application.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from ..repositories import AchievementRepository, ProgressRepository, LearnerRepository
from ..schemas.achievement_schemas import (
    AchievementCreateSchema, AchievementUpdateSchema,
    LearnerAchievementGrantSchema
)


class AchievementService:
    """
    Service class for managing achievement and gamification business logic.
    
    This class encapsulates all business operations related to achievements,
    including achievement definitions, awarding logic, progress tracking,
    and leaderboard management for the Course Companion FTE application.
    """
    
    # Achievement trigger definitions
    ACHIEVEMENT_TRIGGERS = {
        "first_course": "courses_completed",
        "course_master": "courses_completed",
        "quick_learner": "time_to_complete",
        "perfect_score": "perfect_quiz_score",
        "streak_master": "study_streak",
        "knowledge_seeker": "lessons_completed",
        "quiz_champion": "quizzes_passed",
        "explorer": "courses_started",
        "dedicated": "total_time_learning",
        "achievement_hunter": "achievements_earned"
    }
    
    def __init__(self, db: Session):
        """
        Initialize the AchievementService with dependencies.
        
        Args:
            db: SQLAlchemy database session.
        """
        self.db = db
        self.achievement_repo = AchievementRepository(db)
        self.progress_repo = ProgressRepository(db)
        self.learner_repo = LearnerRepository(db)
    
    # Achievement Definition Methods
    
    def create_achievement(
        self,
        achievement_data: AchievementCreateSchema
    ) -> Dict[str, Any]:
        """
        Create a new achievement definition.
        
        Args:
            achievement_data: Achievement creation data.
            
        Returns:
            Dictionary containing the created achievement.
        """
        achievement = self.achievement_repo.create_achievement(achievement_data)
        return {
            "success": True,
            "achievement": {
                "id": achievement.id,
                "name": achievement.name,
                "description": achievement.description,
                "achievement_type": achievement.achievement_type,
                "tier": achievement.tier,
                "points_value": achievement.points_value
            }
        }
    
    def get_achievement(self, achievement_id: int) -> Optional[Dict[str, Any]]:
        """
        Get an achievement by ID.
        
        Args:
            achievement_id: The unique identifier of the achievement.
            
        Returns:
            Achievement details if found.
        """
        achievement = self.achievement_repo.get_achievement_by_id(achievement_id)
        if not achievement:
            return None
        
        return {
            "id": achievement.id,
            "name": achievement.name,
            "description": achievement.description,
            "achievement_type": achievement.achievement_type,
            "category": achievement.category,
            "tier": achievement.tier,
            "icon_url": achievement.icon_url,
            "points_value": achievement.points_value,
            "criteria_type": achievement.criteria_type,
            "criteria_value": achievement.criteria_value,
            "is_active": achievement.is_active
        }
    
    def list_achievements(
        self,
        category: Optional[str] = None,
        tier: Optional[str] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        List all achievements with optional filtering.
        
        Args:
            category: Optional category filter.
            tier: Optional tier filter.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of achievement dictionaries.
        """
        achievements = self.achievement_repo.get_all_achievements(
            category=category,
            tier=tier,
            is_active=True,
            skip=skip,
            limit=limit
        )
        
        return [
            {
                "id": a.id,
                "name": a.name,
                "description": a.description,
                "achievement_type": a.achievement_type,
                "category": a.category,
                "tier": a.tier,
                "icon_url": a.icon_url,
                "points_value": a.points_value
            }
            for a in achievements
        ]
    
    def update_achievement(
        self,
        achievement_id: int,
        update_data: AchievementUpdateSchema
    ) -> Dict[str, Any]:
        """
        Update an achievement definition.
        
        Args:
            achievement_id: The unique identifier of the achievement.
            update_data: Fields to update.
            
        Returns:
            Dictionary containing updated achievement.
        """
        achievement = self.achievement_repo.update_achievement(
            achievement_id, update_data
        )
        if not achievement:
            return {"success": False, "error": "Achievement not found"}
        
        return {"success": True, "achievement": achievement}
    
    # Achievement Awarding Methods
    
    def award_achievement(
        self,
        learner_id: int,
        achievement_id: int,
        source_type: Optional[str] = None,
        source_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Award an achievement to a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            achievement_id: The unique identifier of the achievement.
            source_type: Optional source of the award.
            source_id: Optional source identifier.
            
        Returns:
            Dictionary containing award result.
        """
        # Check if learner already has this achievement
        if self.achievement_repo.has_achievement(learner_id, achievement_id):
            return {
                "success": False,
                "error": "Learner already has this achievement"
            }
        
        achievement = self.achievement_repo.get_achievement_by_id(achievement_id)
        if not achievement:
            return {
                "success": False,
                "error": "Achievement not found"
            }
        
        learner_achievement = self.achievement_repo.award_achievement(
            learner_id, achievement_id, source_type, source_id
        )
        
        return {
            "success": True,
            "message": f"Awarded {achievement.name} to learner",
            "achievement": {
                "id": achievement.id,
                "name": achievement.name,
                "tier": achievement.tier,
                "points_value": achievement.points_value,
                "icon_url": achievement.icon_url
            },
            "learner_points": self.achievement_repo.get_learner_points(learner_id)
        }
    
    def award_achievement_by_name(
        self,
        learner_id: int,
        achievement_name: str,
        source_type: Optional[str] = None,
        source_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Award an achievement to a learner by achievement name.
        
        Args:
            learner_id: The unique identifier of the learner.
            achievement_name: The name of the achievement.
            source_type: Optional source of the award.
            source_id: Optional source identifier.
            
        Returns:
            Dictionary containing award result.
        """
        achievement = self.achievement_repo.get_achievement_by_name(achievement_name)
        if not achievement:
            return {
                "success": False,
                "error": f"Achievement '{achievement_name}' not found"
            }
        
        return self.award_achievement(
            learner_id, achievement.id, source_type, source_id
        )
    
    def check_and_award_achievements(
        self,
        learner_id: int,
        event_type: str,
        event_data: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Check and award achievements based on an event.
        
        Args:
            learner_id: The unique identifier of the learner.
            event_type: The type of event (course_completed, quiz_passed, etc.).
            event_data: Additional event data.
            
        Returns:
            List of newly awarded achievements.
        """
        awarded = []
        
        # Get all relevant achievements based on event type
        if event_type == "course_completed":
            awarded = self._check_course_achievements(learner_id, event_data)
        elif event_type == "quiz_completed":
            awarded = self._check_quiz_achievements(learner_id, event_data)
        elif event_type == "lesson_completed":
            awarded = self._check_lesson_achievements(learner_id, event_data)
        elif event_type == "time_milestone":
            awarded = self._check_time_achievements(learner_id)
        elif event_type == "achievement_earned":
            awarded = self._check_achievement_hunter(learner_id)
        
        return awarded
    
    def _check_course_achievements(
        self,
        learner_id: int,
        event_data: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Check and award course-related achievements.
        
        Args:
            learner_id: The unique identifier of the learner.
            event_data: Event data including course_id.
            
        Returns:
            List of awarded achievements.
        """
        awarded = []
        
        # Get completed course count
        completed = self.progress_repo.get_completed_courses(learner_id)
        course_count = len(completed)
        
        # First course achievement
        if course_count >= 1:
            result = self.award_achievement_by_name(
                learner_id, "first_course", "course_completed"
            )
            if result.get("success"):
                awarded.append(result)
        
        # Course master achievement (5 courses)
        if course_count >= 5:
            result = self.award_achievement_by_name(
                learner_id, "course_master", "course_completed"
            )
            if result.get("success"):
                awarded.append(result)
        
        return awarded
    
    def _check_quiz_achievements(
        self,
        learner_id: int,
        event_data: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Check and award quiz-related achievements.
        
        Args:
            learner_id: The unique identifier of the learner.
            event_data: Event data including score.
            
        Returns:
            List of awarded achievements.
        """
        awarded = []
        
        if not event_data:
            return awarded
        
        score = event_data.get("score_percentage", 0)
        
        # Perfect score achievement
        if score == 100:
            result = self.award_achievement_by_name(
                learner_id, "perfect_score", "quiz_completed"
            )
            if result.get("success"):
                awarded.append(result)
        
        return awarded
    
    def _check_lesson_achievements(
        self,
        learner_id: int,
        event_data: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Check and award lesson-related achievements.
        
        Args:
            learner_id: The unique identifier of the learner.
            event_data: Event data.
            
        Returns:
            List of awarded achievements.
        """
        awarded = []
        
        # Get total completed lessons
        completed_courses = self.progress_repo.get_completed_courses(learner_id)
        total_lessons = sum(
            course.get("total_lessons", 0) 
            for course in completed_courses
        )
        
        # Knowledge seeker achievement
        if total_lessons >= 10:
            result = self.award_achievement_by_name(
                learner_id, "knowledge_seeker", "lesson_completed"
            )
            if result.get("success"):
                awarded.append(result)
        
        return awarded
    
    def _check_time_achievements(self, learner_id: int) -> List[Dict[str, Any]]:
        """
        Check and award time-based achievements.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            List of awarded achievements.
        """
        awarded = []
        
        total_time = self.progress_repo.get_total_learning_time(learner_id)
        total_hours = total_time / 3600
        
        # Dedicated learner achievement (10 hours)
        if total_hours >= 10:
            result = self.award_achievement_by_name(
                learner_id, "dedicated", "time_milestone"
            )
            if result.get("success"):
                awarded.append(result)
        
        return awarded
    
    def _check_achievement_hunter(self, learner_id: int) -> List[Dict[str, Any]]:
        """
        Check and award achievement hunter achievements.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            List of awarded achievements.
        """
        awarded = []
        
        achievement_count = self.achievement_repo.get_achievement_count(learner_id)
        
        # Achievement hunter (5 achievements)
        if achievement_count >= 5:
            result = self.award_achievement_by_name(
                learner_id, "achievement_hunter", "achievement_earned"
            )
            if result.get("success"):
                awarded.append(result)
        
        return awarded
    
    # Learner Achievement Methods
    
    def get_learner_achievements(
        self,
        learner_id: int,
        category: Optional[str] = None,
        tier: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get all achievements for a learner with filtering.
        
        Args:
            learner_id: The unique identifier of the learner.
            category: Optional category filter.
            tier: Optional tier filter.
            
        Returns:
            Dictionary containing achievements and stats.
        """
        achievements = self.achievement_repo.get_learner_achievements(
            learner_id, category=category, tier=tier
        )
        
        total_points = self.achievement_repo.get_learner_points(learner_id)
        
        # Group by tier
        by_tier = {"bronze": [], "silver": [], "gold": [], "platinum": []}
        for achievement in achievements:
            tier = achievement.get("tier", "bronze").lower()
            if tier in by_tier:
                by_tier[tier].append(achievement)
        
        return {
            "achievements": achievements,
            "total_count": len(achievements),
            "total_points": total_points,
            "by_tier": by_tier
        }
    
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
            Progress information for the achievement.
        """
        return self.achievement_repo.get_achievement_progress(learner_id, achievement_id)
    
    def get_available_achievements(
        self,
        learner_id: int
    ) -> List[Dict[str, Any]]:
        """
        Get achievements a learner hasn't earned yet.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            List of available achievements with progress.
        """
        return self.achievement_repo.get_available_achievements(learner_id)
    
    def get_next_achievements(
        self,
        learner_id: int,
        limit: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Get achievements a learner is close to earning.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of achievements to return.
            
        Returns:
            List of upcoming achievements.
        """
        return self.achievement_repo.get_next_achievements(learner_id, limit)
    
    # Leaderboard Methods
    
    def get_learner_rank(self, learner_id: int) -> Dict[str, Any]:
        """
        Get a learner's rank on the leaderboard.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Rank information including position and points.
        """
        return self.achievement_repo.get_leaderboard_position(learner_id)
    
    def get_leaderboard(
        self,
        limit: int = 10,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Get the points leaderboard.
        
        Args:
            limit: Maximum number of learners to return.
            offset: Number of learners to skip.
            
        Returns:
            List of learners with their points and rank.
        """
        top_learners = self.achievement_repo.get_top_learners(limit + offset)
        
        # Get learner details for each
        learner_ids = [l["learner_id"] for l in top_learners]
        learners = self.learner_repo.get_all(skip=offset, limit=limit)
        learner_map = {l.id: l for l in learners}
        
        leaderboard = []
        for entry in top_learners[offset:]:
            learner = learner_map.get(entry["learner_id"])
            if learner:
                leaderboard.append({
                    "rank": entry["rank"],
                    "learner_id": learner.id,
                    "username": learner.username,
                    "display_name": learner.display_name,
                    "avatar_url": learner.avatar_url,
                    "points": entry["total_points"]
                })
        
        return leaderboard
    
    def get_category_leaderboard(
        self,
        category: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get the leaderboard for a specific category.
        
        Args:
            category: The achievement category.
            limit: Maximum number of learners to return.
            
        Returns:
            List of learners with their category points.
        """
        # This would require more complex queries
        return self.get_leaderboard(limit)
    
    # Statistics Methods
    
    def get_achievement_statistics(self, learner_id: int) -> Dict[str, Any]:
        """
        Get comprehensive achievement statistics for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing achievement statistics.
        """
        achievements = self.achievement_repo.get_learner_achievements(learner_id)
        total_points = self.achievement_repo.get_learner_points(learner_id)
        points_by_category = self.achievement_repo.get_points_by_category(learner_id)
        points_by_tier = self.achievement_repo.get_points_by_tier(learner_id)
        
        # Count by tier
        tier_counts = {"bronze": 0, "silver": 0, "gold": 0, "platinum": 0}
        for achievement in achievements:
            tier = achievement.get("tier", "").lower()
            if tier in tier_counts:
                tier_counts[tier] += 1
        
        return {
            "total_achievements": len(achievements),
            "total_points": total_points,
            "tier_counts": tier_counts,
            "points_by_category": points_by_category,
            "points_by_tier": points_by_tier,
            "completion_percentage": self._calculate_completion_percentage(learner_id)
        }
    
    def _calculate_completion_percentage(self, learner_id: int) -> float:
        """
        Calculate the percentage of total achievements earned.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Percentage of achievements earned (0-100).
        """
        earned = self.achievement_repo.get_achievement_count(learner_id)
        available = len(self.achievement_repo.get_all_achievements(is_active=True))
        
        return round(earned / available * 100, 2) if available > 0 else 0
    
    def get_recent_achievements(
        self,
        learner_id: int,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get the most recent achievements for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            limit: Maximum number of achievements to return.
            
        Returns:
            List of recent achievements.
        """
        return self.achievement_repo.get_recent_achievements(learner_id, limit)
