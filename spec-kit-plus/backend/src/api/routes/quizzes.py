"""
Quiz routes.

This module provides endpoints for generating, taking, and reviewing quizzes.
"""

from datetime import datetime
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from src.db import database

router = APIRouter()


class QuizGenerationRequest(BaseModel):
    """Request model for generating a quiz."""

    course_id: str = Field(..., description="The course ID")
    topic_id: str = Field(..., description="The topic to generate questions for")
    num_questions: int = Field(5, ge=1, le=20, description="Number of questions")
    difficulty: str = Field("adaptive", pattern="^(easy|medium|hard|adaptive)$")
    question_types: Optional[list[str]] = Field(None, description="Types of questions to include")


class QuizQuestionResponse(BaseModel):
    """Response model for a quiz question."""

    id: str
    question_type: str
    question: str
    options: Optional[list[dict]]
    hint: Optional[str]
    points: int


class QuizResponse(BaseModel):
    """Response model for a quiz."""

    id: str
    course_id: str
    topic_id: str
    title: str
    difficulty: str
    time_limit_minutes: Optional[int]
    passing_score: int
    questions: list[QuizQuestionResponse]
    created_at: str


class QuizAnswerRequest(BaseModel):
    """Request model for submitting a quiz answer."""

    question_id: str = Field(..., description="The question being answered")
    answer: str = Field(..., description="The learner's answer")


class QuizAnswerResponse(BaseModel):
    """Response model for a quiz answer submission."""

    question_id: str
    is_correct: bool
    correct_answer: str
    explanation: str
    points_earned: int
    current_score: int
    questions_answered: int
    completed: bool


@router.post("/generate")
async def generate_quiz(quiz_request: QuizGenerationRequest):
    """Generate a new quiz with questions."""
    # Verify topic exists
    topic = await database.fetch_one(
        "SELECT id, title FROM topics WHERE id = :topic_id AND module_id IN (SELECT id FROM modules WHERE course_id = :course_id)",
        {"topic_id": quiz_request.topic_id, "course_id": quiz_request.course_id},
    )
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found in specified course",
        )

    # Generate quiz ID
    quiz_id = f"quiz-{uuid4().hex[:12]}"

    # In production, this would call an AI service to generate questions
    # For now, we'll create placeholder questions
    num_questions = quiz_request.num_questions
    time_limit = num_questions * 2  # 2 minutes per question

    # Create quiz
    await database.insert(
        """
        INSERT INTO quizzes (id, course_id, topic_id, title, difficulty, time_limit_minutes, passing_score, created_at)
        VALUES (:id, :course_id, :topic_id, :title, :difficulty, :time_limit, 70, NOW())
        """,
        {
            "id": quiz_id,
            "course_id": quiz_request.course_id,
            "topic_id": quiz_request.topic_id,
            "title": f"Quiz on {topic['title']}",
            "difficulty": quiz_request.difficulty,
            "time_limit": time_limit,
        },
    )

    # Generate placeholder questions
    questions = []
    for i in range(num_questions):
        question_id = f"{quiz_id}-q{i+1}"

        # Create a placeholder question
        await database.insert(
            """
            INSERT INTO questions (id, quiz_id, question_type, question_text, options, correct_answer, explanation, points, hint)
            VALUES (:id, :quiz_id, :type, :question, :options, :answer, :explanation, :points, :hint)
            """,
            {
                "id": question_id,
                "quiz_id": quiz_id,
                "type": "multiple_choice",
                "question": f"Sample question {i+1} about {topic['title']}?",
                "options": '{"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"}',
                "answer": "A",
                "explanation": f"This is the explanation for question {i+1}.",
                "points": 10,
                "hint": f"Think about the key concepts of {topic['title']}.",
            },
        )

        questions.append(
            QuizQuestionResponse(
                id=question_id,
                question_type="multiple_choice",
                question=f"Sample question {i+1} about {topic['title']}?",
                options=[
                    {"id": "A", "text": "Option A"},
                    {"id": "B", "text": "Option B"},
                    {"id": "C", "text": "Option C"},
                    {"id": "D", "text": "Option D"},
                ],
                hint=f"Think about the key concepts of {topic['title']}.",
                points=10,
            )
        )

    return QuizResponse(
        id=quiz_id,
        course_id=quiz_request.course_id,
        topic_id=quiz_request.topic_id,
        title=f"Quiz on {topic['title']}",
        difficulty=quiz_request.difficulty,
        time_limit_minutes=time_limit,
        passing_score=70,
        questions=questions,
        created_at=datetime.utcnow().isoformat(),
    )


@router.get("/{quiz_id}")
async def get_quiz(quiz_id: str):
    """Get quiz details without correct answers."""
    quiz = await database.fetch_one(
        "SELECT * FROM quizzes WHERE id = :quiz_id",
        {"quiz_id": quiz_id},
    )

    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found",
        )

    questions = await database.fetch_all(
        """
        SELECT id, question_type, question_text, hint, points
        FROM questions
        WHERE quiz_id = :quiz_id
        ORDER BY created_at
        """,
        {"quiz_id": quiz_id},
    )

    return {
        "id": quiz["id"],
        "course_id": quiz["course_id"],
        "topic_id": quiz["topic_id"],
        "title": quiz["title"],
        "difficulty": quiz["difficulty"],
        "time_limit_minutes": quiz["time_limit_minutes"],
        "passing_score": quiz["passing_score"],
        "questions": [
            {
                "id": q["id"],
                "question_type": q["question_type"],
                "question": q["question_text"],
                "hint": q["hint"],
                "points": q["points"],
            }
            for q in questions
        ],
    }


@router.get("/{quiz_id}/questions")
async def get_quiz_questions(quiz_id: str):
    """Get all questions for a quiz (for taking the quiz)."""
    quiz = await database.fetch_one(
        "SELECT id FROM quizzes WHERE id = :quiz_id",
        {"quiz_id": quiz_id},
    )

    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found",
        )

    questions = await database.fetch_all(
        """
        SELECT id, question_type, question_text, options, hint, points
        FROM questions
        WHERE quiz_id = :quiz_id
        ORDER BY created_at
        """,
        {"quiz_id": quiz_id},
    )

    return {
        "quiz_id": quiz_id,
        "questions": [
            {
                "id": q["id"],
                "question_type": q["question_type"],
                "question": q["question_text"],
                "options": q["options"],
                "hint": q["hint"],
                "points": q["points"],
            }
            for q in questions
        ],
    }


@router.post("/{quiz_id}/answers")
async def submit_quiz_answer(
    quiz_id: str,
    learner_id: str,
    answer: QuizAnswerRequest,
):
    """Submit an answer to a quiz question."""
    # Get the question
    question = await database.fetch_one(
        """
        SELECT q.*, quizzes.difficulty, quizzes.passing_score
        FROM questions q
        INNER JOIN quizzes ON quizzes.id = q.quiz_id
        WHERE q.id = :question_id AND q.quiz_id = :quiz_id
        """,
        {"question_id": answer.question_id, "quiz_id": quiz_id},
    )

    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    # Check if already answered
    existing = await database.fetch_one(
        "SELECT id FROM quiz_answers WHERE learner_id = :learner_id AND question_id = :question_id",
        {"learner_id": learner_id, "question_id": answer.question_id},
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question already answered",
        )

    # Check answer
    is_correct = answer.answer.upper() == question["correct_answer"].upper()

    # Calculate points
    points_earned = question["points"] if is_correct else 0

    # Record answer
    await database.insert(
        """
        INSERT INTO quiz_answers (learner_id, quiz_id, question_id, answer, is_correct, points_earned, answered_at)
        VALUES (:learner_id, :quiz_id, :question_id, :answer, :is_correct, :points, NOW())
        """,
        {
            "learner_id": learner_id,
            "quiz_id": quiz_id,
            "question_id": answer.question_id,
            "answer": answer.answer,
            "is_correct": is_correct,
            "points": points_earned,
        },
    )

    # Get current score
    score_data = await database.fetch_one(
        """
        SELECT COUNT(*) as answered, SUM(points_earned) as score, COUNT(*) FILTER (WHERE is_correct) as correct
        FROM quiz_answers
        WHERE learner_id = :learner_id AND quiz_id = :quiz_id
        """,
        {"learner_id": learner_id, "quiz_id": quiz_id},
    )

    # Check if quiz is complete
    total_questions = await database.scalar(
        "SELECT COUNT(*) FROM questions WHERE quiz_id = :quiz_id",
        {"quiz_id": quiz_id},
    )
    completed = score_data["answered"] >= total_questions

    return QuizAnswerResponse(
        question_id=answer.question_id,
        is_correct=is_correct,
        correct_answer=question["correct_answer"],
        explanation=question["explanation"],
        points_earned=points_earned,
        current_score=score_data["score"] or 0,
        questions_answered=score_data["answered"],
        completed=completed,
    )


@router.get("/{quiz_id}/results")
async def get_quiz_results(
    quiz_id: str,
    learner_id: str,
    include_answers: bool = True,
):
    """Get results for a completed quiz."""
    # Get quiz
    quiz = await database.fetch_one(
        "SELECT * FROM quizzes WHERE id = :quiz_id",
        {"quiz_id": quiz_id},
    )
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found",
        )

    # Get answers
    answers = await database.fetch_all(
        """
        SELECT qa.*, q.question_text, q.question_type, q.options, q.correct_answer, q.explanation
        FROM quiz_answers qa
        INNER JOIN questions q ON q.id = qa.question_id
        WHERE qa.learner_id = :learner_id AND qa.quiz_id = :quiz_id
        ORDER BY qa.answered_at
        """,
        {"learner_id": learner_id, "quiz_id": quiz_id},
    )

    if not answers:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No answers found for this quiz",
        )

    # Calculate results
    total_questions = await database.scalar(
        "SELECT COUNT(*) FROM questions WHERE quiz_id = :quiz_id",
        {"quiz_id": quiz_id},
    )

    correct_count = sum(1 for a in answers if a["is_correct"])
    total_points = sum(a["points_earned"] for a in answers)
    max_points = sum(
        await database.scalar("SELECT points FROM questions WHERE id = :id", {"id": a["question_id"]})
        for a in answers
    )
    percentage = (total_points / max_points * 100) if max_points > 0 else 0
    passed = percentage >= quiz["passing_score"]

    # Get time taken
    time_taken = None
    if len(answers) == total_questions:
        time_data = await database.fetch_one(
            """
            SELECT MIN(answered_at) as started, MAX(answered_at) as finished
            FROM quiz_answers
            WHERE learner_id = :learner_id AND quiz_id = :quiz_id
            """,
            {"learner_id": learner_id, "quiz_id": quiz_id},
        )
        if time_data["started"] and time_data["finished"]:
            time_taken = (time_data["finished"] - time_data["started"]).total_seconds()

    return {
        "quiz_id": quiz_id,
        "learner_id": learner_id,
        "score": total_points,
        "percentage": round(percentage, 1),
        "passed": passed,
        "correct_count": correct_count,
        "total_questions": total_questions,
        "time_taken_seconds": int(time_taken) if time_taken else None,
        "completed_at": answers[-1]["answered_at"].isoformat() if answers[-1]["answered_at"] else None,
        "question_results": [
            {
                "question_id": a["question_id"],
                "question": a["question_text"],
                "question_type": a["question_type"],
                "learner_answer": a["answer"],
                "is_correct": a["is_correct"],
                "points_earned": a["points_earned"],
                "options": a["options"] if include_answers else None,
                "correct_answer": a["correct_answer"] if include_answers else None,
                "explanation": a["explanation"] if include_answers else None,
            }
            for a in answers
        ],
        "areas_of_strength": [],
        "areas_for_improvement": [],
        "recommendations": [],
    }
