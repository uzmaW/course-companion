from typing import Optional
from pydantic import BaseModel, Field


class AchievementCreateSchema(BaseModel):
    name: str
    description: str
    achievement_type: str
    category: str
    tier: str = "bronze"
    icon_url: Optional[str] = None
    points_value: int = 0
    criteria_type: Optional[str] = None
    criteria_value: Optional[int] = None


class AchievementUpdateSchema(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    icon_url: Optional[str] = None
    points_value: Optional[int] = None
    is_active: Optional[bool] = None


class LearnerAchievementGrantSchema(BaseModel):
    learner_id: str
    achievement_id: str
    source_type: Optional[str] = None
    source_id: Optional[str] = None
