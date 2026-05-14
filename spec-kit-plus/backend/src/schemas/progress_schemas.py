from typing import Optional
from pydantic import BaseModel, Field


class ProgressCreateSchema(BaseModel):
    learner_id: str
    course_id: str
    status: str = "not_started"
    progress_percentage: int = 0


class ProgressUpdateSchema(BaseModel):
    status: Optional[str] = None
    progress_percentage: Optional[int] = None
    time_spent_seconds: Optional[int] = None


class ProgressFilterSchema(BaseModel):
    learner_id: Optional[str] = None
    course_id: Optional[str] = None
    module_id: Optional[str] = None
    status: Optional[str] = None
