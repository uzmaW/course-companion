from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field
from src.db import database

router = APIRouter()


class AccessCheckResponse(BaseModel):
    user_id: str
    tier: str
    features: dict
    limits: dict
    expires_at: Optional[str] = None


class ResourceVerifyRequest(BaseModel):
    resource_type: str
    resource_id: str
    feature: str = "premium_content"


class ResourceVerifyResponse(BaseModel):
    has_access: bool
    resource_type: str
    resource_id: str


@router.get("/check", response_model=AccessCheckResponse)
async def check_access(user_id: str = Query(...)):
    learner = await database.fetch_one(
        "SELECT id, subscription_tier FROM learners WHERE id = :user_id",
        {"user_id": user_id},
    )
    if not learner:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    tier = learner["subscription_tier"] or "free"

    features = {
        "all_chapters": tier in ("premium", "pro", "team"),
        "all_quizzes": tier in ("premium", "pro", "team"),
        "hybrid_features": tier in ("pro", "team"),
        "analytics": tier == "team",
    }

    limits = {
        "chapters_accessible": 12 if tier != "free" else 3,
        "chapters_total": 12,
        "quizzes_accessible": 12 if tier != "free" else 3,
        "quizzes_total": 12,
    }

    return AccessCheckResponse(
        user_id=user_id,
        tier=tier,
        features=features,
        limits=limits,
        expires_at=None,
    )


@router.post("/verify", response_model=ResourceVerifyResponse)
async def verify_access(request: ResourceVerifyRequest):
    return ResourceVerifyResponse(
        has_access=not request.feature.startswith("premium"),
        resource_type=request.resource_type,
        resource_id=request.resource_id,
    )


@router.get("/features")
async def get_available_features():
    return {
        "tiers": [
            {
                "id": "free",
                "name": "Free",
                "price": 0,
                "features": [
                    {"id": "first_3_chapters", "name": "First 3 Chapters", "included": True},
                    {"id": "basic_quizzes", "name": "Basic Quizzes", "included": True},
                ],
            },
            {
                "id": "premium",
                "name": "Premium",
                "price": 9.99,
                "features": [
                    {"id": "all_chapters", "name": "All Chapters", "included": True},
                    {"id": "all_quizzes", "name": "All Quizzes", "included": True},
                ],
            },
            {
                "id": "pro",
                "name": "Pro",
                "price": 19.99,
                "features": [
                    {"id": "hybrid_features", "name": "Hybrid Intelligence", "included": True},
                ],
            },
        ]
    }
