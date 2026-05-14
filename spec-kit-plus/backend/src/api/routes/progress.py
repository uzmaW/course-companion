"""
Progress tracking routes.

This module provides endpoints for tracking learner progress,
streaks, and achievements.
"""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from src.db import database, redis

router = APIRouter()


class LessonCompletionRequest(BaseModel):
    """Request model for recording lesson completion."""

    lesson_id: str = Field(..., description="The completed lesson or topic ID")
    course_id: str = Field(..., description="The course ID")
    time_spent_seconds: Optional[int] = Field(None, ge=0, description="Time spent on the lesson")
    score: Optional[int] = Field(None, ge=0, le=100, description="Score for graded content")
    notes: Optional[str] = Field(None, max_length=1000, description="Learner reflections")


class ProgressResponse(BaseModel):
    """Response model for learner progress."""

    learner_id: str
    course_id: str
    completion_percentage: int
    completed_lessons: int
    total_lessons: int
    current_module_id: Optional[str]
    current_topic_id: Optional[str]
    last_activity_at: str
    time_spent_total_seconds: int
    quiz_average_score: float
    streak_days: int
    xp_earned: int


@router.post("/learners/{learner_id}/completions")
async def record_lesson_completion(
    learner_id: str,
    completion: LessonCompletionRequest,
):
    """Record the completion of a lesson or module."""
    # Verify learner exists
    learner = await database.fetch_one(
        "SELECT id, streak_days FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )
    if not learner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    # Verify lesson exists
    lesson = await database.fetch_one(
        "SELECT id, module_id, estimated_minutes FROM topics WHERE id = :lesson_id",
        {"lesson_id": completion.lesson_id},
    )
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    # Verify enrollment
    enrollment = await database.fetch_one(
        "SELECT * FROM learner_courses WHERE learner_id = :learner_id AND course_id = :course_id",
        {"learner_id": learner_id, "course_id": completion.course_id},
    )
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enrolled in this course",
        )

    # Calculate XP earned (base XP + time bonus)
    base_xp = 10
    time_bonus = min((completion.time_spent_seconds or 0) // 60, 5)
    score_bonus = (completion.score or 100) // 20 if completion.score else 0
    xp_earned = base_xp + time_bonus + score_bonus

    # Record completion
    completion_id = await database.insert(
        """
        INSERT INTO learner_progress (learner_id, course_id, lesson_id, time_spent_seconds, score, xp_earned, completed_at)
        VALUES (:learner_id, :course_id, :lesson_id, :time_spent, :score, :xp, NOW())
        RETURNING id
        """,
        {
            "learner_id": learner_id,
            "course_id": completion.course_id,
            "lesson_id": completion.lesson_id,
            "time_spent": completion.time_spent_seconds,
            "score": completion.score,
            "xp": xp_earned,
        },
    )

    # Update learner XP and streak
    new_streak = learner["streak_days"] or 0
    last_active = await database.fetch_one(
        "SELECT last_activity_at FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )

    if last_active["last_activity_at"]:
        last_date = last_active["last_activity_at"].date()
        today = datetime.utcnow().date()
        if last_date == today - timedelta(days=1):
            new_streak += 1
        elif last_date < today - timedelta(days=1):
            new_streak = 1
    else:
        new_streak = 1

    await database.execute(
        """
        UPDATE learners
        SET total_xp = COALESCE(total_xp, 0) + :xp,
            streak_days = :streak,
            last_activity_at = NOW(),
            updated_at = NOW()
        WHERE id = :learner_id
        """,
        {"learner_id": learner_id, "xp": xp_earned, "streak": new_streak},
    )

    # Update course enrollment
    total_lessons = await database.scalar(
        "SELECT COUNT(*) FROM topics WHERE module_id IN (SELECT id FROM modules WHERE course_id = :course_id)",
        {"course_id": completion.course_id},
    )
    completed_lessons = await database.scalar(
        "SELECT COUNT(DISTINCT lesson_id) FROM learner_progress WHERE learner_id = :learner_id AND course_id = :course_id",
        {"learner_id": learner_id, "course_id": completion.course_id},
    )

    completion_percentage = int((completed_lessons / total_lessons * 100)) if total_lessons > 0 else 100

    await database.execute(
        """
        UPDATE learner_courses
        SET completion_percentage = :percent,
            last_accessed_at = NOW(),
            current_module_id = :module_id,
            current_topic_id = :topic_id
        WHERE learner_id = :learner_id AND course_id = :course_id
        """,
        {
            "learner_id": learner_id,
            "course_id": completion.course_id,
            "percent": completion_percentage,
            "module_id": lesson["module_id"],
            "topic_id": completion.lesson_id,
        },
    )

    # Check for achievements
    achievements_earned = await check_achievements(learner_id, completion.course_id, completed_lessons)

    return {
        "success": True,
        "completion_id": completion_id,
        "xp_earned": xp_earned,
        "new_streak": new_streak,
        "completion_percentage": completion_percentage,
        "achievements_earned": achievements_earned,
    }


async def check_achievements(learner_id: str, course_id: str, completed_lessons: int) -> list[dict]:
    """Check and award achievements based on progress."""
    achievements = []

    # First lesson achievement
    if completed_lessons == 1:
        achievement_id = "first-lesson"
        if not await database.exists(
            "SELECT id FROM learner_achievements WHERE learner_id = :learner_id AND achievement_id = :achievement_id",
            {"learner_id": learner_id, "achievement_id": achievement_id},
        ):
            await database.insert(
                "INSERT INTO learner_achievements (learner_id, achievement_id, course_id, earned_at) VALUES (:learner_id, :achievement_id, :course_id, NOW())",
                {"learner_id": learner_id, "achievement_id": achievement_id, "course_id": course_id},
            )
            achievements.append({"id": achievement_id, "name": "First Steps", "description": "Completed your first lesson"})

    # Lesson streak achievements
    streak_achievements = [
        (7, "week-streak", "Week Warrior", "Learned for 7 consecutive days"),
        (30, "month-streak", "Monthly Master", "Learned for 30 consecutive days"),
    ]

    streak_days = await database.scalar(
        "SELECT streak_days FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )

    for days, ach_id, name, desc in streak_achievements:
        if streak_days >= days:
            if not await database.exists(
                "SELECT id FROM learner_achievements WHERE learner_id = :learner_id AND achievement_id = :achievement_id",
                {"learner_id": learner_id, "achievement_id": ach_id},
            ):
                await database.insert(
                    "INSERT INTO learner_achievements (learner_id, achievement_id, course_id, earned_at) VALUES (:learner_id, :achievement_id, :course_id, NOW())",
                    {"learner_id": learner_id, "achievement_id": ach_id, "course_id": course_id},
                )
                achievements.append({"id": ach_id, "name": name, "description": desc})

    return achievements


@router.get("/courses/{course_id}/leaderboard")
async def get_course_leaderboard(
    course_id: str,
    time_range: str = Query("all_time", pattern="^(daily|weekly|monthly|all_time)$"),
    limit: int = Query(10, ge=1, le=100),
    learner_id: Optional[str] = None,
):
    """Get the course leaderboard."""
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

    # Build query based on time range
    if time_range == "daily":
        date_filter = "AND lp.completed_at >= NOW() - INTERVAL '1 day'"
    elif time_range == "weekly":
        date_filter = "AND lp.completed_at >= NOW() - INTERVAL '7 days'"
    elif time_range == "monthly":
        date_filter = "AND lp.completed_at >= NOW() - INTERVAL '30 days'"
    else:
        date_filter = ""

    query = f"""
        SELECT l.id, l.name, l.avatar_url,
               COALESCE(SUM(lp.xp_earned), 0) as total_xp,
               COALESCE(AVG(lp.score), 0) as avg_score,
               COUNT(DISTINCT lp.lesson_id) as lessons_completed,
               MAX(l.streak_days) as streak_days
        FROM learners l
        INNER JOIN learner_courses lc ON lc.learner_id = l.id
        LEFT JOIN learner_progress lp ON lp.learner_id = l.id AND lp.course_id = :course_id {date_filter}
        WHERE lc.course_id = :course_id
          AND (l.show_in_leaderboard IS NULL OR l.show_in_leaderboard = true)
        GROUP BY l.id
        ORDER BY total_xp DESC
        LIMIT :limit
    """

    entries = await database.fetch_all(query, {"course_id": course_id, "limit": limit})

    # Get learner's rank if specified
    learner_rank = None
    if learner_id:
        rank_query = f"""
            SELECT COUNT(*) + 1 as rank
            FROM (
                SELECT l.id, COALESCE(SUM(lp.xp_earned), 0) as total_xp
                FROM learners l
                INNER JOIN learner_courses lc ON lc.learner_id = l.id
                LEFT JOIN learner_progress lp ON lp.learner_id = l.id AND lp.course_id = :course_id {date_filter}
                WHERE lc.course_id = :course_id
                  AND (l.show_in_leaderboard IS NULL OR l.show_in_leaderboard = true)
                GROUP BY l.id
                HAVING COALESCE(SUM(lp.xp_earned), 0) > (
                    SELECT COALESCE(SUM(lp2.xp_earned), 0)
                    FROM learner_progress lp2
                    WHERE lp2.learner_id = :learner_id AND lp2.course_id = :course_id
                )
            ) ranked
        """
        learner_rank = await database.scalar(rank_query, {"course_id": course_id, "learner_id": learner_id})

    return {
        "course_id": course_id,
        "time_range": time_range,
        "entries": [
            {
                "rank": i + 1,
                "learner_id": e["id"],
                "name": e["name"],
                "avatar_url": e["avatar_url"],
                "total_xp": e["total_xp"],
                "average_score": round(e["avg_score"], 1) if e["avg_score"] else 0,
                "lessons_completed": e["lessons_completed"],
                "streak_days": e["streak_days"] or 0,
            }
            for i, e in enumerate(entries)
        ],
        "total_participants": await database.scalar(
            "SELECT COUNT(DISTINCT learner_id) FROM learner_courses WHERE course_id = :course_id",
            {"course_id": course_id},
        ),
        "learner_rank": learner_rank,
        "updated_at": datetime.utcnow().isoformat(),
    }


@router.get("/learners/{learner_id}/streaks")
async def get_learner_streaks(learner_id: str):
    """Get streak information for a learner."""
    # Verify learner exists
    learner = await database.fetch_one(
        "SELECT streak_days, longest_streak, last_activity_at FROM learners WHERE id = :learner_id",
        {"learner_id": learner_id},
    )
    if not learner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found",
        )

    # Get activity calendar for the past 90 days
    activity = await database.fetch_all(
        """
        SELECT DATE(completed_at) as date, COUNT(*) as lessons
        FROM learner_progress
        WHERE learner_id = :learner_id
          AND completed_at >= NOW() - INTERVAL '90 days'
        GROUP BY DATE(completed_at)
        ORDER BY date
        """,
        {"learner_id": learner_id},
    )

    return {
        "learner_id": learner_id,
        "current_streak": learner["streak_days"] or 0,
        "longest_streak": learner["longest_streak"] or 0,
        "last_activity_at": learner["last_activity_at"].isoformat() if learner["last_activity_at"] else None,
        "activity_calendar": [
            {"date": str(a["date"]), "lessons": a["lessons"]}
            for a in activity
        ],
    }


@router.get("/courses/{course_id}/progress/{learner_id}")
async def get_learner_course_progress(
    course_id: str,
    learner_id: str,
):
    """Get detailed progress for a specific course."""
    # Verify enrollment
    progress = await database.fetch_one(
        """
        SELECT lc.*,
               COUNT(DISTINCT lp.lesson_id) as completed_lessons,
               COUNT(DISTINCT m.id) as total_modules
        FROM learner_courses lc
        LEFT JOIN modules m ON m.course_id = lc.course_id
        LEFT JOIN learner_progress lp ON lp.learner_id = lc.learner_id
                                    AND lp.course_id = lc.course_id
                                    AND lp.lesson_id IS NOT NULL
        WHERE lc.learner_id = :learner_id AND lc.course_id = :course_id
        GROUP BY lc.id
        """,
        {"learner_id": learner_id, "course_id": course_id},
    )

    if not progress:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not enrolled in this course",
        )

    # Get module-by-module progress
    modules = await database.fetch_all(
        """
        SELECT m.id, m.title, m.order_index,
               COUNT(DISTINCT t.id) as total_topics,
               COUNT(DISTINCT lp.lesson_id) as completed_topics
        FROM modules m
        LEFT JOIN topics t ON t.module_id = m.id
        LEFT JOIN learner_progress lp ON lp.lesson_id = t.id
                                    AND lp.learner_id = :learner_id
        WHERE m.course_id = :course_id
        GROUP BY m.id
        ORDER BY m.order_index
        """,
        {"learner_id": learner_id, "course_id": course_id},
    )

    return {
        "learner_id": learner_id,
        "course_id": course_id,
        "completion_percentage": progress["completion_percentage"] or 0,
        "completed_lessons": progress["completed_lessons"] or 0,
        "total_lessons": progress["total_modules"] or 0,
        "current_module_id": progress["current_module_id"],
        "current_topic_id": progress["current_topic_id"],
        "enrolled_at": progress["enrolled_at"].isoformat() if progress["enrolled_at"] else None,
        "last_accessed_at": progress["last_accessed_at"].isoformat() if progress["last_accessed_at"] else None,
        "modules": [
            {
                "id": m["id"],
                "title": m["title"],
                "order_index": m["order_index"],
                "total_topics": m["total_topics"],
                "completed_topics": m["completed_topics"],
                "completion_percentage": int((m["completed_topics"] / m["total_topics"] * 100)) if m["total_topics"] > 0 else 100,
            }
            for m in modules
        ],
    }
