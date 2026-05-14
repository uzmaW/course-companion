"""
Learner Repository Module

This module provides data access operations for learner entities,
including CRUD operations and specialized queries for the Course Companion FTE application.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime
from ..models import Learner
from ..schemas.learner_schemas import LearnerCreateSchema, LearnerUpdateSchema


class LearnerRepository:
    """
    Repository class for managing Learner data access operations.
    
    This class encapsulates all database operations related to learners,
    providing a clean interface between the service layer and the data layer.
    """
    
    def __init__(self, db: Session):
        """
        Initialize the LearnerRepository with a database session.
        
        Args:
            db: SQLAlchemy database session for operations.
        """
        self.db = db
    
    def create(self, learner_data: LearnerCreateSchema) -> Learner:
        """
        Create a new learner record in the database.
        
        Args:
            learner_data: Schema containing learner creation data.
            
        Returns:
            The created Learner instance.
        """
        learner = Learner(
            email=learner_data.email,
            username=learner_data.username,
            display_name=learner_data.display_name,
            password_hash=learner_data.password_hash,
            timezone=learner_data.timezone,
            preferred_language=learner_data.preferred_language,
            avatar_url=learner_data.avatar_url,
            bio=learner_data.bio,
            is_active=learner_data.is_active if hasattr(learner_data, 'is_active') else True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.db.add(learner)
        self.db.commit()
        self.db.refresh(learner)
        return learner
    
    def get_by_id(self, learner_id: int) -> Optional[Learner]:
        """
        Retrieve a learner by their unique identifier.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            The Learner instance if found, None otherwise.
        """
        return self.db.query(Learner).filter(Learner.id == learner_id).first()
    
    def get_by_email(self, email: str) -> Optional[Learner]:
        """
        Retrieve a learner by their email address.
        
        Args:
            email: The email address to search for.
            
        Returns:
            The Learner instance if found, None otherwise.
        """
        return self.db.query(Learner).filter(Learner.email == email).first()
    
    def get_by_username(self, username: str) -> Optional[Learner]:
        """
        Retrieve a learner by their username.
        
        Args:
            username: The username to search for.
            
        Returns:
            The Learner instance if found, None otherwise.
        """
        return self.db.query(Learner).filter(Learner.username == username).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Learner]:
        """
        Retrieve all learners with pagination support.
        
        Args:
            skip: Number of records to skip (for pagination).
            limit: Maximum number of records to return.
            
        Returns:
            List of Learner instances.
        """
        return self.db.query(Learner).offset(skip).limit(limit).all()
    
    def get_active_learners(self, skip: int = 0, limit: int = 100) -> List[Learner]:
        """
        Retrieve all active learners with pagination.
        
        Args:
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of active Learner instances.
        """
        return self.db.query(Learner).filter(
            Learner.is_active == True
        ).offset(skip).limit(limit).all()
    
    def search_learners(
        self, 
        search_term: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Learner]:
        """
        Search learners by name, email, or username.
        
        Args:
            search_term: The search query string.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of matching Learner instances.
        """
        search_pattern = f"%{search_term}%"
        return self.db.query(Learner).filter(
            or_(
                Learner.display_name.ilike(search_pattern),
                Learner.email.ilike(search_pattern),
                Learner.username.ilike(search_pattern)
            )
        ).offset(skip).limit(limit).all()
    
    def update(
        self, 
        learner_id: int, 
        learner_data: LearnerUpdateSchema
    ) -> Optional[Learner]:
        """
        Update an existing learner's information.
        
        Args:
            learner_id: The unique identifier of the learner to update.
            learner_data: Schema containing the update data.
            
        Returns:
            The updated Learner instance if found, None otherwise.
        """
        learner = self.get_by_id(learner_id)
        if not learner:
            return None
        
        update_data = learner_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(learner, field, value)
        
        learner.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(learner)
        return learner
    
    def update_password(self, learner_id: int, new_password_hash: str) -> bool:
        """
        Update a learner's password hash.
        
        Args:
            learner_id: The unique identifier of the learner.
            new_password_hash: The new password hash to set.
            
        Returns:
            True if update was successful, False if learner not found.
        """
        learner = self.get_by_id(learner_id)
        if not learner:
            return False
        
        learner.password_hash = new_password_hash
        learner.updated_at = datetime.utcnow()
        self.db.commit()
        return True
    
    def deactivate(self, learner_id: int) -> bool:
        """
        Deactivate a learner account.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            True if deactivation was successful, False if learner not found.
        """
        learner = self.get_by_id(learner_id)
        if not learner:
            return False
        
        learner.is_active = False
        learner.updated_at = datetime.utcnow()
        self.db.commit()
        return True
    
    def activate(self, learner_id: int) -> bool:
        """
        Activate a learner account.
        
        Args:
            learner_id: The unique identifier of the learner.
            
        Returns:
            True if activation was successful, False if learner not found.
        """
        learner = self.get_by_id(learner_id)
        if not learner:
            return False
        
        learner.is_active = True
        learner.updated_at = datetime.utcnow()
        self.db.commit()
        return True
    
    def delete(self, learner_id: int) -> bool:
        """
        Permanently delete a learner record.
        
        Args:
            learner_id: The unique identifier of the learner to delete.
            
        Returns:
            True if deletion was successful, False if learner not found.
        """
        learner = self.get_by_id(learner_id)
        if not learner:
            return False
        
        self.db.delete(learner)
        self.db.commit()
        return True
    
    def count(self) -> int:
        """
        Get the total count of learners in the database.
        
        Returns:
            The total number of learners.
        """
        return self.db.query(Learner).count()
    
    def count_active(self) -> int:
        """
        Get the count of active learners.
        
        Returns:
            The number of active learners.
        """
        return self.db.query(Learner).filter(Learner.is_active == True).count()
    
    def email_exists(self, email: str, exclude_learner_id: Optional[int] = None) -> bool:
        """
        Check if an email address is already in use.
        
        Args:
            email: The email address to check.
            exclude_learner_id: Optional learner ID to exclude from the check.
            
        Returns:
            True if the email exists, False otherwise.
        """
        query = self.db.query(Learner).filter(Learner.email == email)
        if exclude_learner_id:
            query = query.filter(Learner.id != exclude_learner_id)
        return query.first() is not None
    
    def username_exists(
        self, 
        username: str, 
        exclude_learner_id: Optional[int] = None
    ) -> bool:
        """
        Check if a username is already taken.
        
        Args:
            username: The username to check.
            exclude_learner_id: Optional learner ID to exclude from the check.
            
        Returns:
            True if the username exists, False otherwise.
        """
        query = self.db.query(Learner).filter(Learner.username == username)
        if exclude_learner_id:
            query = query.filter(Learner.id != exclude_learner_id)
        return query.first() is not None
