"""
Learner management routes.

This module provides endpoints for managing learner profiles,
preferences, and personal data.
"""

from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field

from src.db import database

router = APIRouter()


class LearnerProfileUpdate(BaseModel):
    """Request model for updating learner profile."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)
    avatar_url: Optional[str] = None
    timezone: Optional[str] = Field(None, max_length=50)
    preferred_language: Optional[str] = Field(None, max_length=10)


class LearnerPreferencesUpdate(BaseModel):
    """Request model for updating learner preferences."""

    daily_goal_minutes: Optional[int] = Field(None, ge=5, le=120)
    email_notifications: Optional[bool] = None
    push_notifications: Optional[bool] = None
    weekly_progress_reports: Optional[bool] = None
    difficulty_preference: Optional[str] = Field(None, pattern="^(easier|balanced|challenging)$")
    show_in_leaderboard: Optional[bool] = None


class LearnerResponse(BaseModel):
    """Response model for learner data."""

    id: str
    email: str
    name: str
    bio: Optional[str]
    avatar_url: Optional[str]
    timezone: Optional[str]
    preferred_language: str
    total_xp: int
    level: int
    streak_days: int
    courses_enrolled: int
    courses_completed: int
    created_at: str
    last_active_at: str


class LearnerStatsResponse(BaseModel):
    """Response model for learner statistics."""

    learner_id: str
    total_learning_time_seconds: int
    lessons_completed: int
    quizzes_completed: int
    average_quiz_score: float
    current_streak: int
    longest_streak: int
    achievements_earned: int
    total_xp: int
    level: int
    rank: Optional[int]
    weekly_activity: list[dict]
    monthly_progress: list[dict]


@router.get("/{learner_id}", response_model=LearnerResponse)
async def get_learner(learner_id: str):
    """Get learner profile by ID."""
    learner = await database.fetch_one(
        """
        SELECT l.*,
               COUNT(DISTINCT lc.course_id) as courses_enrolled,
               COUNT(DISTINCT CASE WHEN lc.completion_percentage = 100 THEN lc.course_id END) as courses_completed
        FROM learners l
        LEFT JOIN learner_courses lc ON lc.learner_id = l.id
        WHERE l.id = :learner_id
        GROUP BY l.id
        """,
        {"learner_id": learner_id},
    )

    if not learner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    # Calculate level from XP (simple formula: level = floor(sqrt(xp / 100)))
    level = int((learner["total_xp"] or 0) ** 0.5 // 10) + 1

    return LearnerResponse(
        id=learner["id"],
        email=learner["email"],
        name=learner["name"],
        bio=learner["bio"],
        avatar_url=learner["avatar_url"],
        timezone=learner["timezone"],
        preferred_language=learner["preferred_language"] or "en",
        total_xp=learner["total_xp"] or 0,
        level=level,
        streak_days=learner["streak_days"] or 0,
        courses_enrolled=learner["courses_enrolled"] or 0,
        courses_completed=learner["courses_completed"] or 0,
        created_at=learner["created_at"].isoformat() if learner["created_at"] else "",
        last_active_at=learner["last_active_at"].isoformat() if learner["last_active_at"] else "",
    )


@router.put("/{learner_id}", response_model=LearnerResponse)
async def update_learner(learner_id: str, update_data: LearnerProfileUpdate):
    """Update learner profile."""
    # Verify learner exists
    existing = await database.fetch_one(
        "SELECT id FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    # Build dynamic update query
    update_fields = []
    params = {"learner_id": learner_id}

    if update_data.name is not None:
        update_fields.append("name = :name")
        params["name"] = update_data.name
    if update_data.bio is not None:
        update_fields.append("bio = :bio")
        params["bio"] = update_data.bio
    if update_data.avatar_url is not None:
        update_fields.append("avatar_url = :avatar_url")
        params["avatar_url"] = update_data.avatar_url
    if update_data.timezone is not None:
        update_fields.append("timezone = :timezone")
        params["timezone"] = update_data.timezone
    if update_data.preferred_language is not None:
        update_fields.append("preferred_language = :language")
        params["language"] = update_data.preferred_language

    if update_fields:
        update_fields.append("updated_at = NOW()")
        query = f"UPDATE learners SET {', '.join(update_fields)} WHERE id = :learner_id"
        await database.execute(query, params)

    return await get_learner(learner_id)


@router.get("/{learner_id}/stats", response_model=LearnerStatsResponse)
async def get_learner_stats(
    learner_id: str,
    time_range: str = Query("week", pattern="^(week|month|year|all)$"),
):
    """Get detailed learner statistics."""
    # Verify learner exists
    existing = await database.fetch_one(
        "SELECT id FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    # Get basic stats
    stats = await database.fetch_one(
        """
        SELECT
            COALESCE(SUM(time_spent_seconds), 0) as total_time,
            COUNT(DISTINCT lesson_id) as lessons_completed,
            COUNT(DISTINCT quiz_id) as quizzes_completed,
            AVG(score) as avg_score,
            MAX(streak_days) as current_streak,
            MAX(longest_streak) as longest_streak,
            COUNT(DISTINCT achievement_id) as achievements,
            COALESCE(SUM(xp_earned), 0) as total_xp
        FROM learner_progress
        WHERE learner_id = :learner_id
        """,
        {"learner_id": learner_id},
    )

    # Calculate level
    total_xp = stats["total_xp"] or 0
    level = int(total_xp ** 0.5 // 10) + 1

    # Get rank from leaderboard
    rank = await database.scalar(
        """
        SELECT COUNT(*) + 1
        FROM (
            SELECT learner_id, SUM(xp_earned) as total_xp
            FROM learner_progress
            GROUP BY learner_id
            HAVING SUM(xp_earned) > :xp
        ) ranked
        """,
        {"xp": total_xp},
    )

    # Get weekly activity (simplified)
    weekly_activity = await database.fetch_all(
        """
        SELECT
            DATE(completed_at) as date,
            COUNT(*) as lessons_completed,
            SUM(time_spent_seconds) as time_spent
        FROM learner_progress
        WHERE learner_id = :learner_id
          AND completed_at >= NOW() - INTERVAL '7 days'
        GROUP BY DATE(completed_at)
        ORDER BY date
        """,
        {"learner_id": learner_id},
    )

    # Get monthly progress
    monthly_progress = await database.fetch_all(
        """
        SELECT
            DATE_TRUNC('month', completed_at) as month,
            COUNT(DISTINCT lesson_id) as lessons,
            COUNT(DISTINCT quiz_id) as quizzes
        FROM learner_progress
        WHERE learner_id = :learner_id
          AND completed_at >= NOW() - INTERVAL '12 months'
        GROUP BY DATE_TRUNC('month', completed_at)
        ORDER BY month
        """,
        {"learner_id": learner_id},
    )

    return LearnerStatsResponse(
        learner_id=learner_id,
        total_learning_time_seconds=stats["total_time"] or 0,
        lessons_completed=stats["lessons_completed"] or 0,
        quizzes_completed=stats["quizzes_completed"] or 0,
        average_quiz_score=stats["avg_score"] or 0,
        current_streak=stats["current_streak"] or 0,
        longest_streak=stats["longest_streak"] or 0,
        achievements_earned=stats["achievements"] or 0,
        total_xp=total_xp,
        level=level,
        rank=rank,
        weekly_activity=[
            {
                "date": str(w["date"]),
                "lessons_completed": w["lessons_completed"],
                "time_spent": w["time_spent"] or 0,
            }
            for w in weekly_activity
        ],
        monthly_progress=[
            {
                "month": str(m["month"].strftime("%Y-%m")) if m["month"] else "",
                "lessons": m["lessons"],
                "quizzes": m["quizzes"],
            }
            for m in monthly_progress
        ],
    )


@router.get("/{learner_id}/preferences")
async def get_learner_preferences(learner_id: str):
    """Get learner preferences."""
    existing = await database.fetch_one(
        "SELECT id FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    preferences = await database.fetch_one(
        "SELECT * FROM learner_preferences WHERE learner_id = :learner_id",
        {"learner_id": learner_id},
    )

    if not preferences:
        # Return defaults
        return {
            "learner_id": learner_id,
            "daily_goal_minutes": 30,
            "email_notifications": True,
            "push_notifications": True,
            "weekly_progress_reports": True,
            "difficulty_preference": "balanced",
            "show_in_leaderboard": True,
        }

    return preferences


@router.put("/{learner_id}/preferences")
async def update_learner_preferences(
    learner_id: str,
    prefs: LearnerPreferencesUpdate,
):
    """Update learner preferences."""
    # Verify learner exists
    existing = await database.fetch_one(
        "SELECT id FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    # Check if preferences exist
    prefs_exists = await database.fetch_one(
        "SELECT learner_id FROM learner_preferences WHERE learner_id = :learner_id",
        {"learner_id": learner_id},
    )

    # Build update
    update_fields = []
    params = {"learner_id": learner_id}

    if prefs.daily_goal_minutes is not None:
        update_fields.append("daily_goal_minutes = :goal")
        params["goal"] = prefs.daily_goal_minutes
    if prefs.email_notifications is not None:
        update_fields.append("email_notifications = :email")
        params["email"] = prefs.email_notifications
    if prefs.push_notifications is not None:
        update_fields.append("push_notifications = :push")
        params["push"] = prefs.push_notifications
    if prefs.weekly_progress_reports is not None:
        update_fields.append("weekly_progress_reports = :reports")
        params["reports"] = prefs.weekly_progress_reports
    if prefs.difficulty_preference is not None:
        update_fields.append("difficulty_preference = :diff")
        params["diff"] = prefs.difficulty_preference
    if prefs.show_in_leaderboard is not None:
        update_fields.append("show_in_leaderboard = :leaderboard")
        params["leaderboard"] = prefs.show_in_leaderboard

    if not prefs_exists:
        # Insert new preferences
        await database.insert(
            """
            INSERT INTO learner_preferences (learner_id, daily_goal_minutes, email_notifications,
                                            push_notifications, weekly_progress_reports,
                                            difficulty_preference, show_in_leaderboard, updated_at)
            VALUES (:learner_id, :goal, :email, :push, :reports, :diff, :leaderboard, NOW())
            """,
            params,
        )
    elif update_fields:
        update_fields.append("updated_at = NOW()")
        query = f"UPDATE learner_preferences SET {', '.join(update_fields)} WHERE learner_id = :learner_id"
        await database.execute(query, params)

    return await get_learner_preferences(learner_id)


@router.get("/{learner_id}/enrolled-courses")
async def get_enrolled_courses(learner_id: str):
    """Get all courses a learner is enrolled in."""
    # Verify learner exists
    existing = await database.fetch_one(
        "SELECT id FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    courses = await database.fetch_all(
        """
        SELECT c.*, lc.enrolled_at, lc.completion_percentage, lc.last_accessed_at
        FROM courses c
        INNER JOIN learner_courses lc ON lc.course_id = c.id
        WHERE lc.learner_id = :learner_id
        ORDER BY lc.last_accessed_at DESC
        """,
        {"learner_id": learner_id},
    )

    return {
        "learner_id": learner_id,
        "courses": [
            {
                "id": c["id"],
                "title": c["title"],
                "description": c["description"],
                "difficulty": c["difficulty"],
                "thumbnail_url": c["thumbnail_url"],
                "enrolled_at": c["enrolled_at"].isoformat() if c["enrolled_at"] else None,
                "completion_percentage": c["completion_percentage"] or 0,
                "last_accessed_at": c["last_accessed_at"].isoformat() if c["last_accessed_at"] else None,
            }
            for c in courses
        ],
    }


@router.post("/{learner_id}/enroll/{course_id}")
async def enroll_in_course(learner_id: str, course_id: str):
    """Enroll a learner in a course."""
    # Verify learner exists
    learner = await database.fetch_one(
        "SELECT id FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )
    if not learner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    # Verify course exists
    course = await database.fetch_one(
        "SELECT id FROM courses WHERE id = :course_id",
        {"course_id": course_id},
    )
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    # Check if already enrolled
    existing = await database.fetch_one(
        "SELECT learner_id FROM learner_courses WHERE learner_id = :learner_id AND course_id = :course_id",
        {"learner_id": learner_id, "course_id": course_id},
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already enrolled in this course",
        )

    # Enroll
    await database.insert(
        """
        INSERT INTO learner_courses (learner_id, course_id, enrolled_at, completion_percentage)
        VALUES (:learner_id, :course_id, NOW(), 0)
        """,
        {"learner_id": learner_id, "course_id": course_id},
    )

    return {
        "message": "Successfully enrolled in course",
        "learner_id": learner_id,
        "course_id": course_id,
    }


@router.get("/{learner_id}/activity")
async def get_recent_activity(
    learner_id: str,
    limit: int = Query(20, ge=1, le=100),
):
    """Get recent learning activity for a learner."""
    # Verify learner exists
    existing = await database.fetch_one(
        "SELECT id FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    activity = await database.fetch_all(
        """
        SELECT lp.*, c.title as course_title, t.title as topic_title
        FROM learner_progress lp
        LEFT JOIN courses c ON c.id = lp.course_id
        LEFT JOIN topics t ON t.id = lp.lesson_id
        WHERE lp.learner_id = :learner_id
        ORDER BY lp.completed_at DESC
        LIMIT :limit
        """,
        {"learner_id": learner_id, "limit": limit},
    )

    return {
        "learner_id": learner_id,
        "activity": [
            {
                "id": a["id"],
                "type": "lesson" if a["lesson_id"] else "quiz",
                "course_id": a["course_id"],
                "course_title": a["course_title"],
                "lesson_id": a["lesson_id"],
                "lesson_title": a["topic_title"],
                "quiz_id": a["quiz_id"],
                "score": a["score"],
                "xp_earned": a["xp_earned"],
                "time_spent_seconds": a["time_spent_seconds"],
                "completed_at": a["completed_at"].isoformat() if a["completed_at"] else None,
            }
            for a in activity
        ],
    }
