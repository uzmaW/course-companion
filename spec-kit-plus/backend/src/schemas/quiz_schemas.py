from typing import Optional
from pydantic import BaseModel, Field


class QuizCreateSchema(BaseModel):
    title: str
    description: Optional[str] = None
    course_id: str
    topic_id: str
    time_limit_minutes: Optional[int] = None
    passing_score: int = 70


class QuizUpdateSchema(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    time_limit_minutes: Optional[int] = None
    passing_score: Optional[int] = None


class QuizAttemptCreateSchema(BaseModel):
    quiz_id: str
    learner_id: str


class QuizAnswerSubmitSchema(BaseModel):
    attempt_id: str
    question_id: str
    selected_option_ids: list[str] = Field(default_factory=list)
    text_answer: Optional[str] = None
