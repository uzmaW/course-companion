"""
Database models for Course Companion.

This module defines all SQLAlchemy models for the application database.
"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    UniqueConstraint,
    JSON,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column

from src.db.connection import Base


class Learner(Base):
    """Learner user model."""

    __tablename__ = "learners"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255))
    bio: Mapped[Optional[str]] = mapped_column(Text)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500))
    timezone: Mapped[Optional[str]] = mapped_column(String(50))
    preferred_language: Mapped[str] = mapped_column(String(10), default="en")

    # Gamification
    total_xp: Mapped[int] = mapped_column(Integer, default=0)
    streak_days: Mapped[int] = mapped_column(Integer, default=0)
    longest_streak: Mapped[int] = mapped_column(Integer, default=0)

    # Preferences (JSON)
    preferences: Mapped[Optional[dict]] = mapped_column(JSON)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_activity_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Relationships
    enrollments: Mapped[List["LearnerCourse"]] = relationship("LearnerCourse", back_populates="learner")
    progress: Mapped[List["LearnerProgress"]] = relationship("LearnerProgress", back_populates="learner")
    achievements: Mapped[List["LearnerAchievement"]] = relationship("LearnerAchievement", back_populates="learner")

    def __repr__(self):
        return f"<Learner(id={self.id}, email={self.email}, name={self.name})>"


class Course(Base):
    """Course model."""

    __tablename__ = "courses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    short_description: Mapped[Optional[str]] = mapped_column(String(500))
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(500))
    preview_video_url: Mapped[Optional[str]] = mapped_column(String(500))
    difficulty: Mapped[str] = mapped_column(String(20), default="beginner")
    estimated_hours: Mapped[int] = mapped_column(Integer, default=0)
    tags: Mapped[List[str]] = mapped_column(JSON)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    language: Mapped[str] = mapped_column(String(20), default="en")
    price: Mapped[float] = mapped_column(Float, default=0.0)
    currency: Mapped[str] = mapped_column(String(10), default="USD")
    average_rating: Mapped[Optional[float]] = mapped_column(Float)
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    enrollment_count: Mapped[int] = mapped_column(Integer, default=0)
    category_id: Mapped[Optional[str]] = mapped_column(String(36))
    author: Mapped[str] = mapped_column(String(100), default="Course Companion Team")
    instructor_id: Mapped[Optional[str]] = mapped_column(String(36))
    version: Mapped[str] = mapped_column(String(20), default="1.0.0")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Relationships
    modules: Mapped[List["Module"]] = relationship("Module", back_populates="course", cascade="all, delete-orphan")
    enrollments: Mapped[List["LearnerCourse"]] = relationship("LearnerCourse", back_populates="course")

    def __repr__(self):
        return f"<Course(id={self.id}, title={self.title}, difficulty={self.difficulty})>"


class Module(Base):
    """Course module model."""

    __tablename__ = "modules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    course_id: Mapped[str] = mapped_column(String(36), ForeignKey("courses.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=60)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    course: Mapped["Course"] = relationship("Course", back_populates="modules")
    topics: Mapped[List["Topic"]] = relationship("Topic", back_populates="module", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Module(id={self.id}, title={self.title}, course_id={self.course_id})>"


class Topic(Base):
    """Course topic/lesson model."""

    __tablename__ = "topics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    module_id: Mapped[str] = mapped_column(String(36), ForeignKey("modules.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    content_type: Mapped[str] = mapped_column(String(20), default="text")  # text, video, interactive, quiz
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=15)

    # Learning objectives
    learning_objectives: Mapped[List[str]] = mapped_column(JSON)
    keywords: Mapped[List[str]] = mapped_column(JSON)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    module: Mapped["Module"] = relationship("Module", back_populates="topics")
    quizzes: Mapped[List["Quiz"]] = relationship("Quiz", back_populates="topic")

    def __repr__(self):
        return f"<Topic(id={self.id}, title={self.title}, module_id={self.module_id})>"


class LearnerCourse(Base):
    """Learner-course enrollment."""

    __tablename__ = "learner_courses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    learner_id: Mapped[str] = mapped_column(String(36), ForeignKey("learners.id"), nullable=False)
    course_id: Mapped[str] = mapped_column(String(36), ForeignKey("courses.id"), nullable=False)

    # Progress tracking
    completion_percentage: Mapped[int] = mapped_column(Integer, default=0)
    current_module_id: Mapped[Optional[str]] = mapped_column(String(36))
    current_topic_id: Mapped[Optional[str]] = mapped_column(String(36))

    # Timestamps
    enrolled_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_accessed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Relationships
    learner: Mapped["Learner"] = relationship("Learner", back_populates="enrollments")
    course: Mapped["Course"] = relationship("Course", back_populates="enrollments")

    def __repr__(self):
        return f"<LearnerCourse(learner_id={self.learner_id}, course_id={self.course_id}, progress={self.completion_percentage}%)>"


class LearnerProgress(Base):
    """Learner progress for individual lessons and activities."""

    __tablename__ = "learner_progress"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    learner_id: Mapped[str] = mapped_column(String(36), ForeignKey("learners.id"), nullable=False)
    course_id: Mapped[str] = mapped_column(String(36), nullable=False)
    lesson_id: Mapped[Optional[str]] = mapped_column(String(36))  # Topic ID
    quiz_id: Mapped[Optional[str]] = mapped_column(String(36))

    # Activity data
    time_spent_seconds: Mapped[Optional[int]] = mapped_column(Integer)
    score: Mapped[Optional[int]] = mapped_column(Integer)  # 0-100
    xp_earned: Mapped[int] = mapped_column(Integer, default=0)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    # Timestamp
    completed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    learner: Mapped["Learner"] = relationship("Learner", back_populates="progress")

    def __repr__(self):
        return f"<LearnerProgress(learner_id={self.learner_id}, lesson_id={self.lesson_id}, xp={self.xp_earned})>"


class Quiz(Base):
    """Quiz model."""

    __tablename__ = "quizzes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    course_id: Mapped[str] = mapped_column(String(36), nullable=False)
    topic_id: Mapped[str] = mapped_column(String(36), ForeignKey("topics.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    difficulty: Mapped[str] = mapped_column(String(20), default="adaptive")
    time_limit_minutes: Mapped[Optional[int]] = mapped_column(Integer)
    passing_score: Mapped[int] = mapped_column(Integer, default=70)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    topic: Mapped["Topic"] = relationship("Topic", back_populates="quizzes")
    questions: Mapped[List["Question"]] = relationship("Question", back_populates="quiz", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Quiz(id={self.id}, title={self.title}, topic_id={self.topic_id})>"


class Question(Base):
    """Quiz question model."""

    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    quiz_id: Mapped[str] = mapped_column(String(36), ForeignKey("quizzes.id"), nullable=False)
    question_type: Mapped[str] = mapped_column(String(30), nullable=False)  # multiple_choice, true_false, short_answer
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    options: Mapped[Optional[dict]] = mapped_column(JSON)  # For multiple choice
    correct_answer: Mapped[str] = mapped_column(String(500), nullable=False)
    explanation: Mapped[Optional[str]] = mapped_column(Text)
    points: Mapped[int] = mapped_column(Integer, default=10)
    hint: Mapped[Optional[str]] = mapped_column(Text)
    order_index: Mapped[int] = mapped_column(Integer, default=0)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="questions")

    def __repr__(self):
        return f"<Question(id={self.id}, type={self.question_type}, quiz_id={self.quiz_id})>"


class QuizAnswer(Base):
    """Learner's quiz answers."""

    __tablename__ = "quiz_answers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    learner_id: Mapped[str] = mapped_column(String(36), nullable=False)
    quiz_id: Mapped[str] = mapped_column(String(36), nullable=False)
    question_id: Mapped[str] = mapped_column(String(36), nullable=False)
    attempt_id: Mapped[Optional[str]] = mapped_column(String(36))
    answer: Mapped[Optional[str]] = mapped_column(String(500))
    selected_option_ids: Mapped[Optional[list]] = mapped_column(JSON)
    text_answer: Mapped[Optional[str]] = mapped_column(Text)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    points_earned: Mapped[int] = mapped_column(Integer, default=0)

    # Timestamp
    answered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<QuizAnswer(learner_id={self.learner_id}, question_id={self.question_id}, correct={self.is_correct})>"


class AchievementDefinition(Base):
    """Achievement definition model."""

    __tablename__ = "achievement_definitions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    icon_url: Mapped[str] = mapped_column(String(500), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # progress, social, mastery
    tier: Mapped[str] = mapped_column(String(20), nullable=False)  # bronze, silver, gold, platinum
    points: Mapped[int] = mapped_column(Integer, default=0)
    criteria: Mapped[Optional[dict]] = mapped_column(JSON)

    def __repr__(self):
        return f"<AchievementDefinition(id={self.id}, name={self.name}, tier={self.tier})>"


class LearnerAchievement(Base):
    """Learner's earned achievements."""

    __tablename__ = "learner_achievements"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    learner_id: Mapped[str] = mapped_column(String(36), ForeignKey("learners.id"), nullable=False)
    achievement_id: Mapped[str] = mapped_column(String(36), nullable=False)
    course_id: Mapped[Optional[str]] = mapped_column(String(36))
    earned_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    learner: Mapped["Learner"] = relationship("Learner", back_populates="achievements")

    def __repr__(self):
        return f"<LearnerAchievement(learner_id={self.learner_id}, achievement_id={self.achievement_id})>"


class LearnerPreference(Base):
    """Learner preferences model."""

    __tablename__ = "learner_preferences"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    learner_id: Mapped[str] = mapped_column(String(36), ForeignKey("learners.id"), unique=True, nullable=False)

    # Goal settings
    daily_goal_minutes: Mapped[int] = mapped_column(Integer, default=30)

    # Notification preferences
    email_notifications: Mapped[bool] = mapped_column(Boolean, default=True)
    push_notifications: Mapped[bool] = mapped_column(Boolean, default=True)
    weekly_progress_reports: Mapped[bool] = mapped_column(Boolean, default=True)

    # Learning preferences
    difficulty_preference: Mapped[str] = mapped_column(String(20), default="balanced")  # easier, balanced, challenging

    # Privacy
    show_in_leaderboard: Mapped[bool] = mapped_column(Boolean, default=True)

    # Timestamps
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<LearnerPreference(learner_id={self.learner_id}, daily_goal={self.daily_goal_minutes}min)>"


class SearchHistory(Base):
    """Search history for learners."""

    __tablename__ = "search_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    learner_id: Mapped[str] = mapped_column(String(36), nullable=False)
    query: Mapped[str] = mapped_column(String(500), nullable=False)
    result_count: Mapped[int] = mapped_column(Integer, default=0)
    searched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<SearchHistory(learner_id={self.learner_id}, query={self.query})>"


class QuizOption(Base):
    """Quiz question options model."""

    __tablename__ = "quiz_options"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    question_id: Mapped[str] = mapped_column(String(36), ForeignKey("questions.id"), nullable=False)
    option_text: Mapped[str] = mapped_column(Text, nullable=False)
    option_letter: Mapped[Optional[str]] = mapped_column(String(1))
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0)

    def __repr__(self):
        return f"<QuizOption(id={self.id}, question_id={self.question_id})>"


class QuizAttempt(Base):
    """Quiz attempt tracking model."""

    __tablename__ = "quiz_attempts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    learner_id: Mapped[str] = mapped_column(String(36), ForeignKey("learners.id"), nullable=False)
    quiz_id: Mapped[str] = mapped_column(String(36), ForeignKey("quizzes.id"), nullable=False)
    score_percentage: Mapped[Optional[int]] = mapped_column(Integer)
    total_correct: Mapped[Optional[int]] = mapped_column(Integer, default=0)
    total_questions: Mapped[Optional[int]] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="in_progress")
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<QuizAttempt(id={self.id}, learner_id={self.learner_id}, quiz_id={self.quiz_id}, score={self.score_percentage})>"


class QuizQuestion(Base):
    """Alias for Question model used by repositories."""

    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    quiz_id: Mapped[str] = mapped_column(String(36), ForeignKey("quizzes.id"), nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[str] = mapped_column(String(30), nullable=False)
    options: Mapped[Optional[dict]] = mapped_column(JSON)
    correct_answer: Mapped[str] = mapped_column(String(500), nullable=False)
    explanation: Mapped[Optional[str]] = mapped_column(Text)
    points: Mapped[int] = mapped_column(Integer, default=10)
    hint: Mapped[Optional[str]] = mapped_column(Text)
    order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<QuizQuestion(id={self.id}, type={self.question_type}, quiz_id={self.quiz_id})>"


# Repository aliases — map expected names to actual models
Progress = LearnerProgress
CourseModule = Module
CourseLesson = Topic
Question = QuizQuestion
Achievement = AchievementDefinition


class CourseCategory(Base):
    """Course category model (stub - table not yet created)."""
    __tablename__ = "course_categories"
    __table__ = Table(
        "course_categories",
        Base.metadata,
        Column("id", String(36), primary_key=True),
        Column("name", String(100), nullable=False),
        Column("description", Text),
        Column("icon_url", String(500)),
    )


class CourseTag(Base):
    """Course-tag association model (stub - table not yet created)."""
    __tablename__ = "course_tags"
    __table__ = Table(
        "course_tags",
        Base.metadata,
        Column("course_id", String(36), ForeignKey("courses.id"), primary_key=True),
        Column("tag_id", String(36), ForeignKey("tags.id"), primary_key=True),
    )


class Tag(Base):
    """Tag model (stub - table not yet created)."""
    __tablename__ = "tags"
    __table__ = Table(
        "tags",
        Base.metadata,
        Column("id", String(36), primary_key=True),
        Column("name", String(50), nullable=False, unique=True),
    )
