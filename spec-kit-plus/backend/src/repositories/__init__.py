"""
Repositories Package

This package contains repository classes for data access operations,
providing a clean abstraction layer between the service layer and the database.
"""

from .course_repository import CourseRepository
from .learner_repository import LearnerRepository
from .progress_repository import ProgressRepository
from .quiz_repository import QuizRepository
from .achievement_repository import AchievementRepository
from .search_repository import SearchRepository

__all__ = [
    "CourseRepository",
    "LearnerRepository",
    "ProgressRepository",
    "QuizRepository",
    "AchievementRepository",
    "SearchRepository",
]
