from typing import Optional
from pydantic import BaseModel, Field


class CourseSearchParams(BaseModel):
    query: Optional[str] = None
    category_id: Optional[str] = None
    difficulty_level: Optional[str] = None
    is_free: Optional[bool] = None
    category_ids: Optional[list[str]] = None
    difficulty_levels: Optional[list[str]] = None
    languages: Optional[list[str]] = None
    min_rating: Optional[float] = None
    max_duration_hours: Optional[float] = None
    tags: Optional[list[str]] = None
    sort_by: str = "relevance"
    sort_order: str = "desc"
