"""
Achievement routes.

This module provides endpoints for managing learner achievements and badges.
"""

from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from src.db import database

router = APIRouter()


class AchievementDefinition(BaseModel):
    """Achievement definition model."""

    id: str
    name: str
    description: str
    icon_url: str
    category: str
    tier: str  # bronze, silver, gold, platinum
    points: int
    criteria: dict


class LearnerAchievement(BaseModel):
    """Learner's earned achievement."""

    id: str
    achievement_id: str
    achievement_name: str
    description: str
    icon_url: str
    category: str
    tier: str
    points: int
    earned_at: str
    course_id: Optional[str]


class AchievementProgress(BaseModel):
    """Progress toward an unearned achievement."""

    achievement_id: str
    name: str
    description: str
    icon_url: str
    category: str
    tier: str
    points: int
    current_progress: int
    target_progress: int
    percentage: float


@router.get("/definitions")
async def get_achievement_definitions():
    """Get all available achievement definitions."""
    achievements = await database.fetch_all(
        """
        SELECT id, name, description, icon_url, category, tier, points, criteria
        FROM achievement_definitions
        ORDER BY tier, category, points
        """,
    )

    return {
        "achievements": [
            {
                "id": a["id"],
                "name": a["name"],
                "description": a["description"],
                "icon_url": a["icon_url"],
                "category": a["category"],
                "tier": a["tier"],
                "points": a["points"],
                "criteria": a["criteria"] or {},
            }
            for a in achievements
        ],
    }


@router.get("/learners/{learner_id}", response_model=list[LearnerAchievement])
async def get_learner_achievements(
    learner_id: str,
    course_id: Optional[str] = None,
    include_progress: bool = True,
):
    """Get all achievements earned by a learner."""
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

    # Get earned achievements
    query = """
        SELECT la.id, la.achievement_id, la.course_id, la.earned_at,
               ad.name, ad.description, ad.icon_url, ad.category, ad.tier, ad.points
        FROM learner_achievements la
        INNER JOIN achievement_definitions ad ON ad.id = la.achievement_id
        WHERE la.learner_id = :learner_id
    """
    params = {"learner_id": learner_id}

    if course_id:
        query += " AND la.course_id = :course_id"
        params["course_id"] = course_id

    query += " ORDER BY la.earned_at DESC"

    achievements = await database.fetch_all(query, params)

    return [
        LearnerAchievement(
            id=a["id"],
            achievement_id=a["achievement_id"],
            achievement_name=a["name"],
            description=a["description"],
            icon_url=a["icon_url"],
            category=a["category"],
            tier=a["tier"],
            points=a["points"],
            earned_at=a["earned_at"].isoformat() if a["earned_at"] else "",
            course_id=a["course_id"],
        )
        for a in achievements
    ]


@router.get("/learners/{learner_id}/progress")
async def get_achievement_progress(
    learner_id: str,
    course_id: Optional[str] = None,
):
    """Get progress toward unearned achievements."""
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

    # Get all achievement definitions
    definitions = await database.fetch_all(
        "SELECT * FROM achievement_definitions",
    )

    # Get already earned achievements
    earned_ids = set(
        row["achievement_id"]
        for row in await database.fetch_all(
            "SELECT achievement_id FROM learner_achievements WHERE learner_id = :learner_id",
            {"learner_id": learner_id},
        )
    )

    # Get learner stats for progress calculation
    stats = await database.fetch_one(
        """
        SELECT COUNT(DISTINCT lesson_id) as lessons,
               COUNT(DISTINCT quiz_id) as quizzes,
               SUM(xp_earned) as total_xp,
               MAX(streak_days) as streak
        FROM learner_progress
        WHERE learner_id = :learner_id
        """,
        {"learner_id": learner_id},
    )

    progress_list = []
    for defn in definitions:
        if defn["id"] in earned_ids:
            continue

        criteria = defn.get("criteria") or {}
        current = 0
        target = criteria.get("target", 1)

        # Calculate progress based on criteria type
        criteria_type = criteria.get("type")
        if criteria_type == "lessons":
            current = stats["lessons"] or 0
        elif criteria_type == "quizzes":
            current = stats["quizzes"] or 0
        elif criteria_type == "xp":
            current = stats["total_xp"] or 0
        elif criteria_type == "streak":
            current = stats["streak"] or 0
        elif criteria_type == "perfect_quiz":
            # Would need more complex query
            current = 0

        percentage = min(current / target * 100, 100) if target > 0 else 0

        progress_list.append(
            AchievementProgress(
                achievement_id=defn["id"],
                name=defn["name"],
                description=defn["description"],
                icon_url=defn["icon_url"],
                category=defn["category"],
                tier=defn["tier"],
                points=defn["points"],
                current_progress=current,
                target_progress=target,
                percentage=round(percentage, 1),
            )
        )

    # Sort by percentage (most complete first)
    progress_list.sort(key=lambda x: x.percentage, reverse=True)

    return {
        "learner_id": learner_id,
        "course_id": course_id,
        "in_progress": progress_list,
    }


@router.get("/learners/{learner_id}/stats")
async def get_achievement_stats(learner_id: str):
    """Get overall achievement statistics for a learner."""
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

    # Get achievement counts by tier
    tier_counts = await database.fetch_all(
        """
        SELECT ad.tier, COUNT(*) as count, SUM(ad.points) as points
        FROM learner_achievements la
        INNER JOIN achievement_definitions ad ON ad.id = la.achievement_id
        WHERE la.learner_id = :learner_id
        GROUP BY ad.tier
        """,
        {"learner_id": learner_id},
    )

    # Get category counts
    category_counts = await database.fetch_all(
        """
        SELECT ad.category, COUNT(*) as count
        FROM learner_achievements la
        INNER JOIN achievement_definitions ad ON ad.id = la.achievement_id
        WHERE la.learner_id = :learner_id
        GROUP BY ad.category
        """,
        {"learner_id": learner_id},
    )

    # Calculate totals
    total_earned = sum(row["count"] for row in tier_counts)
    total_points = sum(row["points"] or 0 for row in tier_counts)

    # Get recent achievements
    recent = await database.fetch_all(
        """
        SELECT la.earned_at, ad.name, ad.tier
        FROM learner_achievements la
        INNER JOIN achievement_definitions ad ON ad.id = la.achievement_id
        WHERE la.learner_id = :learner_id
        ORDER BY la.earned_at DESC
        LIMIT 5
        """,
        {"learner_id": learner_id},
    )

    return {
        "learner_id": learner_id,
        "total_earned": total_earned,
        "total_points": total_points,
        "by_tier": {
            row["tier"]: {"count": row["count"], "points": row["points"] or 0}
            for row in tier_counts
        },
        "by_category": {row["category"]: row["count"] for row in category_counts},
        "recent_achievements": [
            {
                "name": r["name"],
                "tier": r["tier"],
                "earned_at": r["earned_at"].isoformat() if r["earned_at"] else None,
            }
            for r in recent
        ],
    }


@router.post("/award")
async def award_achievement(
    learner_id: str,
    achievement_id: str,
    course_id: Optional[str] = None,
):
    """Manually award an achievement to a learner."""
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

    # Verify achievement definition exists
    definition = await database.fetch_one(
        "SELECT id, points FROM achievement_definitions WHERE id = :achievement_id",
        {"achievement_id": achievement_id},
    )
    if not definition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Achievement not found",
        )

    # Check if already earned
    existing = await database.fetch_one(
        "SELECT id FROM learner_achievements WHERE learner_id = :learner_id AND achievement_id = :achievement_id",
        {"learner_id": learner_id, "achievement_id": achievement_id},
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Achievement already earned",
        )

    # Award the achievement
    await database.insert(
        """
        INSERT INTO learner_achievements (learner_id, achievement_id, course_id, earned_at)
        VALUES (:learner_id, :achievement_id, :course_id, NOW())
        """,
        {"learner_id": learner_id, "achievement_id": achievement_id, "course_id": course_id},
    )

    # Award XP
    await database.execute(
        """
        UPDATE learners
        SET total_xp = COALESCE(total_xp, 0) + :points,
            updated_at = NOW()
        WHERE id = :learner_id
        """,
        {"learner_id": learner_id, "points": definition["points"]},
    )

    return {
        "success": True,
        "learner_id": learner_id,
        "achievement_id": achievement_id,
        "xp_earned": definition["points"],
    }
