"""
Learner Service Module

This module provides business logic for learner management operations,
including authentication, profile management, and integration with
progress and achievement tracking for the Course Companion FTE application.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import secrets
import hashlib
from passlib.context import CryptContext

from ..repositories import LearnerRepository, ProgressRepository, AchievementRepository
from ..schemas.learner_schemas import (
    LearnerCreateSchema, LearnerUpdateSchema, LearnerLoginSchema,
    TokenResponseSchema
)


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class LearnerService:
    """
    Service class for managing learner-related business logic.
    
    This class encapsulates all business operations related to learners,
    including authentication, profile management, and coordination with
    progress and achievement systems.
    """
    
    def __init__(self, db: Session):
        """
        Initialize the LearnerService with dependencies.
        
        Args:
            db: SQLAlchemy database session.
        """
        self.db = db
        self.learner_repo = LearnerRepository(db)
        self.progress_repo = ProgressRepository(db)
        self.achievement_repo = AchievementRepository(db)
    
    # Authentication Methods
    
    def hash_password(self, password: str) -> str:
        """
        Hash a password using bcrypt.
        
        Args:
            password: The plain text password.
            
        Returns:
            The hashed password.
        """
        return pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify a password against its hash.
        
        Args:
            plain_password: The plain text password.
            hashed_password: The stored password hash.
            
        Returns:
            True if the password matches, False otherwise.
        """
        return pwd_context.verify(plain_password, hashed_password)
    
    def create_password_hash(self, password: str) -> str:
        """
        Create a password hash for storage.
        
        Args:
            password: The password to hash.
            
        Returns:
            Secure password hash.
        """
        return self.hash_password(password)
    
    def register_learner(
        self,
        learner_data: LearnerCreateSchema
    ) -> Dict[str, Any]:
        """
        Register a new learner account.
        
        Args:
            learner_data: Registration data including email, username, and password.
            
        Returns:
            Dictionary containing the created learner and authentication token.
        """
        # Check if email already exists
        if self.learner_repo.email_exists(learner_data.email):
            return {
                "success": False,
                "error": "Email already registered"
            }
        
        # Check if username already exists
        if self.learner_repo.username_exists(learner_data.username):
            return {
                "success": False,
                "error": "Username already taken"
            }
        
        # Hash the password
        password_hash = self.hash_password(learner_data.password)
        
        # Create the learner
        learner = self.learner_repo.create(learner_data)
        
        # Generate authentication token
        token = self._generate_token(learner.id)
        
        return {
            "success": True,
            "learner": {
                "id": learner.id,
                "email": learner.email,
                "username": learner.username,
                "display_name": learner.display_name
            },
            "token": token,
            "token_type": "bearer"
        }
    
    def authenticate_learner(
        self,
        login_data: LearnerLoginSchema
    ) -> Dict[str, Any]:
        """
        Authenticate a learner and return a token.
        
        Args:
            login_data: Login credentials.
            
        Returns:
            Dictionary containing authentication result and token.
        """
        # Find learner by email
        learner = self.learner_repo.get_by_email(login_data.email)
        
        if not learner:
            return {
                "success": False,
                "error": "Invalid email or password"
            }
        
        # Verify password
        if not self.verify_password(login_data.password, learner.password_hash):
            return {
                "success": False,
                "error": "Invalid email or password"
            }
        
        # Check if learner is active
        if not learner.is_active:
            return {
                "success": False,
                "error": "Account is deactivated"
            }
        
        # Generate token
        token = self._generate_token(learner.id)
        
        return {
            "success": True,
            "learner": {
                "id": learner.id,
                "email": learner.email,
                "username": learner.username,
                "display_name": learner.display_name,
                "avatar_url": learner.avatar_url
            },
            "token": token,
            "token_type": "bearer"
        }
    
    def _generate_token(self, learner_id: int, expires_delta: int = 24) -> str:
        """
        Generate a simple auth token.
        
        Args:
            learner_id: The learner ID to encode.
            expires_delta: Token expiration in hours.
            
        Returns:
            Encoded token string.
        """
        expire = datetime.utcnow() + timedelta(hours=expires_delta)
        token_data = f"{learner_id}:{expire.isoformat()}"
        token_hash = hashlib.sha256(token_data.encode()).hexdigest()
        return f"{learner_id}.{token_hash}"
    
    def validate_token(self, token: str) -> Optional[int]:
        """
        Validate an auth token and extract learner ID.
        
        Args:
            token: The auth token to validate.
            
        Returns:
            Learner ID if valid, None otherwise.
        """
        try:
            parts = token.split(".")
            if len(parts) != 2:
                return None
            
            learner_id = int(parts[0])
            learner = self.learner_repo.get_by_id(learner_id)
            
            if not learner or not learner.is_active:
                return None
            
            return learner_id
        except (ValueError, IndexError):
            return None
    
    def change_password(
        self,
        learner_id: int,
        current_password: str,
        new_password: str
    ) -> Dict[str, Any]:
        """
        Change a learner's password.
        
        Args:
            learner_id: The unique identifier of the learner.
            current_password: The current password.
            new_password: The new password.
            
        Returns:
            Dictionary containing success status.
        """
        learner = self.learner_repo.get_by_id(learner_id)
        if not learner:
            return {"success": False, "error": "Learner not found"}
        
        if not self.verify_password(current_password, learner.password_hash):
            return {"success": False, "error": "Current password is incorrect"}
        
        new_hash = self.hash_password(new_password)
        success = self.learner_repo.update_password(learner_id, new_hash)
        
        return {"success": success}
    
    # Profile Management Methods
    
    def get_learner_profile(self, learner_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a complete learner profile with stats.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing profile information and stats.
        """
        learner = self.learner_repo.get_by_id(learner_id)
        if not learner:
            return None
        
        # Get achievement stats
        achievements = self.achievement_repo.get_learner_achievements(learner_id)
        total_points = self.achievement_repo.get_learner_points(learner_id)
        
        # Get progress stats
        in_progress = self.progress_repo.get_in_progress_courses(learner_id)
        completed = self.progress_repo.get_completed_courses(learner_id)
        total_time = self.progress_repo.get_total_learning_time(learner_id)
        
        return {
            "id": learner.id,
            "email": learner.email,
            "username": learner.username,
            "display_name": learner.display_name,
            "avatar_url": learner.avatar_url,
            "bio": learner.bio,
            "timezone": learner.timezone,
            "preferred_language": learner.preferred_language,
            "is_active": learner.is_active,
            "created_at": learner.created_at,
            "stats": {
                "total_achievements": len(achievements),
                "total_points": total_points,
                "courses_in_progress": len(in_progress),
                "courses_completed": len(completed),
                "total_learning_hours": round(total_time / 3600, 2)
            },
            "recent_achievements": self.achievement_repo.get_recent_achievements(learner_id, limit=3)
        }
    
    def update_learner_profile(
        self,
        learner_id: int,
        update_data: LearnerUpdateSchema
    ) -> Dict[str, Any]:
        """
        Update a learner's profile.
        
        Args:
            learner_id: The unique identifier of the learner.
            update_data: Fields to update.
            
        Returns:
            Dictionary containing updated profile.
        """
        learner = self.learner_repo.update(learner_id, update_data)
        if not learner:
            return {"success": False, "error": "Learner not found"}
        
        return {
            "success": True,
            "learner": {
                "id": learner.id,
                "email": learner.email,
                "username": learner.username,
                "display_name": learner.display_name,
                "avatar_url": learner.avatar_url,
                "bio": learner.bio,
                "timezone": learner.timezone,
                "preferred_language": learner.preferred_language
            }
        }
    
    def update_avatar(self, learner_id: int, avatar_url: str) -> bool:
        """
        Update a learner's avatar URL.
        
        Args:
            learner_id: The unique identifier of the learner.
            avatar_url: The new avatar URL.
            
        Returns:
            True if update was successful, False otherwise.
        """
        from ..schemas.learner_schemas import LearnerUpdateSchema
        schema = LearnerUpdateSchema(avatar_url=avatar_url)
        return self.learner_repo.update(learner_id, schema) is not None
    
    # Account Management Methods
    
    def deactivate_account(self, learner_id: int) -> Dict[str, Any]:
        """
        Deactivate a learner account.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing deactivation result.
        """
        success = self.learner_repo.deactivate(learner_id)
        return {"success": success}
    
    def reactivate_account(self, learner_id: int) -> Dict[str, Any]:
        """
        Reactivate a learner account.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing reactivation result.
        """
        success = self.learner_repo.activate(learner_id)
        return {"success": success}
    
    def delete_account(self, learner_id: int) -> Dict[str, Any]:
        """
        Permanently delete a learner account.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing deletion result.
        """
        # This would typically cascade delete related data
        success = self.learner_repo.delete(learner_id)
        return {"success": success}
    
    # Search and Discovery Methods
    
    def search_learners(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Search for learners by name, email, or username.
        
        Args:
            search_term: The search query.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of matching learners.
        """
        learners = self.learner_repo.search_learners(search_term, skip, limit)
        return [
            {
                "id": l.id,
                "username": l.username,
                "display_name": l.display_name,
                "avatar_url": l.avatar_url
            }
            for l in learners
        ]
    
    def get_learners_by_ids(self, learner_ids: List[int]) -> List[Dict[str, Any]]:
        """
        Get multiple learners by their IDs.
        
        Args:
            learner_ids: List of learner IDs.
            
        Returns:
            List of learner dictionaries.
        """
        learners = self.db.query(Learner).filter(
            Learner.id.in_(learner_ids)
        ).all()
        
        return [
            {
                "id": l.id,
                "username": l.username,
                "display_name": l.display_name,
                "avatar_url": l.avatar_url
            }
            for l in learners
        ]
    
    # Dashboard and Statistics Methods
    
    def get_learner_dashboard(self, learner_id: int) -> Dict[str, Any]:
        """
        Get a comprehensive dashboard for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing dashboard data.
        """
        profile = self.get_learner_profile(learner_id)
        if not profile:
            return {}
        
        in_progress = self.progress_repo.get_in_progress_courses(learner_id)
        recent_activity = self.progress_repo.get_recent_activity(learner_id, limit=5)
        next_achievements = self.achievement_repo.get_next_achievements(learner_id, limit=3)
        leaderboard = self.achievement_repo.get_leaderboard_position(learner_id)
        
        return {
            "profile": profile,
            "courses_in_progress": in_progress[:5],
            "recent_activity": recent_activity,
            "next_achievements": next_achievements,
            "leaderboard": leaderboard
        }
    
    def get_learning_stats(self, learner_id: int) -> Dict[str, Any]:
        """
        Get detailed learning statistics for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            Dictionary containing learning statistics.
        """
        total_time = self.progress_repo.get_total_learning_time(learner_id)
        completed_courses = self.progress_repo.get_completed_courses(learner_id)
        achievements = self.achievement_repo.get_learner_achievements(learner_id)
        
        # Calculate study streak (simplified)
        recent_activity = self.progress_repo.get_recent_activity(learner_id, limit=10)
        study_days = set()
        for activity in recent_activity:
            if activity.get("activity_time"):
                activity_date = activity["activity_time"].date()
                study_days.add(activity_date)
        
        return {
            "total_learning_time_seconds": total_time,
            "total_learning_time_hours": round(total_time / 3600, 2),
            "courses_completed": len(completed_courses),
            "total_achievements": len(achievements),
            "total_points": self.achievement_repo.get_learner_points(learner_id),
            "study_days_count": len(study_days),
            "points_by_category": self.achievement_repo.get_points_by_category(learner_id),
            "points_by_tier": self.achievement_repo.get_points_by_tier(learner_id)
        }
