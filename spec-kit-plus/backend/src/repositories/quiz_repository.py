"""
Quiz Repository Module

This module provides data access operations for quiz and assessment data,
including quiz attempts, answers, results, and performance analytics
for the Course Companion FTE application.
"""

from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc, case
from datetime import datetime
from ..models import (
    Quiz, QuizQuestion, QuizOption, QuizAttempt, QuizAnswer,
    Learner, Course, CourseModule, CourseLesson
)
from ..schemas.quiz_schemas import (
    QuizCreateSchema, QuizUpdateSchema, QuizAttemptCreateSchema,
    QuizAnswerSubmitSchema
)


class QuizRepository:
    """
    Repository class for managing Quiz data access operations.

    This class encapsulates all database operations related to quizzes,
    providing methods for quiz management, attempt tracking, answer grading,
    and performance analytics for the Course Companion FTE application.
    """

    def __init__(self, db: Session):
        """
        Initialize the QuizRepository with a database session.

        Args:
            db: SQLAlchemy database session for operations.
        """
        self.db = db

    # Quiz Management Methods

    def create_quiz(self, quiz_data: QuizCreateSchema) -> Quiz:
        """Create a new quiz in the database."""
        quiz = Quiz(
            title=quiz_data.title,
            description=quiz_data.description,
            course_id=quiz_data.course_id,
            topic_id=quiz_data.topic_id,
            time_limit_minutes=quiz_data.time_limit_minutes,
            passing_score=quiz_data.passing_score if quiz_data.passing_score else 70,
            created_at=datetime.utcnow(),
        )
        self.db.add(quiz)
        self.db.commit()
        self.db.refresh(quiz)
        return quiz

    def get_quiz_by_id(self, quiz_id: str) -> Optional[Quiz]:
        """Retrieve a quiz by its unique identifier."""
        return self.db.query(Quiz).filter(Quiz.id == quiz_id).first()

    def get_quiz_by_lesson(self, lesson_id: str) -> Optional[Quiz]:
        """Retrieve a quiz associated with a specific lesson."""
        return self.db.query(Quiz).filter(
            Quiz.topic_id == lesson_id
        ).first()

    def get_all_quizzes(
        self,
        skip: int = 0,
        limit: int = 100,
        course_id: Optional[str] = None
    ) -> List[Quiz]:
        """Retrieve all quizzes with optional filtering."""
        query = self.db.query(Quiz)
        if course_id:
            query = query.filter(Quiz.course_id == course_id)
        return query.offset(skip).limit(limit).all()

    def update_quiz(
        self,
        quiz_id: str,
        quiz_data: QuizUpdateSchema
    ) -> Optional[Quiz]:
        """Update an existing quiz."""
        quiz = self.get_quiz_by_id(quiz_id)
        if not quiz:
            return None
        update_data = quiz_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(quiz, field, value)
        quiz.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(quiz)
        return quiz

    def delete_quiz(self, quiz_id: str) -> bool:
        """Delete a quiz and all associated questions and attempts."""
        quiz = self.get_quiz_by_id(quiz_id)
        if not quiz:
            return False
        self.db.delete(quiz)
        self.db.commit()
        return True

    # Quiz Question Methods

    def add_question(
        self,
        quiz_id: str,
        question_text: str,
        question_type: str,
        points: int = 1,
        explanation: Optional[str] = None,
        order: int = 0
    ) -> QuizQuestion:
        """Add a question to a quiz."""
        question = QuizQuestion(
            quiz_id=quiz_id,
            question_text=question_text,
            question_type=question_type,
            points=points,
            explanation=explanation,
            order=order,
            created_at=datetime.utcnow()
        )
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question

    def add_option(
        self,
        question_id: str,
        option_text: str,
        is_correct: bool = False,
        order: int = 0
    ) -> QuizOption:
        """Add an option to a quiz question."""
        option = QuizOption(
            question_id=question_id,
            option_text=option_text,
            is_correct=is_correct,
            order=order
        )
        self.db.add(option)
        self.db.commit()
        self.db.refresh(option)
        return option

    def get_questions_with_options(self, quiz_id: str) -> List[Dict[str, Any]]:
        """Get all questions and options for a quiz."""
        questions = self.db.query(QuizQuestion).filter(
            QuizQuestion.quiz_id == quiz_id
        ).order_by(QuizQuestion.order).all()

        result = []
        for question in questions:
            options = self.db.query(QuizOption).filter(
                QuizOption.question_id == question.id
            ).order_by(QuizOption.order).all()

            result.append({
                "id": question.id,
                "question_text": question.question_text,
                "question_type": question.question_type,
                "points": question.points,
                "explanation": question.explanation,
                "order": question.order,
                "options": [
                    {
                        "id": opt.id,
                        "option_text": opt.option_text,
                        "order": opt.order
                    }
                    for opt in options
                ]
            })
        return result

    # Quiz Attempt Methods

    def start_attempt(
        self,
        learner_id: str,
        quiz_id: str
    ) -> QuizAttempt:
        """Start a new quiz attempt for a learner."""
        attempt = QuizAttempt(
            learner_id=learner_id,
            quiz_id=quiz_id,
            started_at=datetime.utcnow(),
            status="in_progress",
            created_at=datetime.utcnow()
        )
        self.db.add(attempt)
        self.db.commit()
        self.db.refresh(attempt)
        return attempt

    def get_attempt_by_id(self, attempt_id: str) -> Optional[QuizAttempt]:
        """Retrieve a quiz attempt by its unique identifier."""
        return self.db.query(QuizAttempt).filter(
            QuizAttempt.id == attempt_id
        ).first()

    def get_attempt_for_quiz(
        self,
        learner_id: str,
        quiz_id: str
    ) -> Optional[QuizAttempt]:
        """Get the current in-progress attempt for a learner and quiz."""
        return self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.learner_id == learner_id,
                QuizAttempt.quiz_id == quiz_id,
                QuizAttempt.status == "in_progress"
            )
        ).first()

    def get_attempt_count(self, learner_id: str, quiz_id: str) -> int:
        """Get the number of attempts for a learner on a specific quiz."""
        return self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.learner_id == learner_id,
                QuizAttempt.quiz_id == quiz_id,
                QuizAttempt.status.in_(["completed", "graded"])
            )
        ).count()

    def can_attempt_quiz(self, learner_id: str, quiz_id: str) -> Tuple[bool, str]:
        """Check if a learner can attempt a quiz based on attempt limits."""
        quiz = self.get_quiz_by_id(quiz_id)
        if not quiz:
            return False, "Quiz not found"

        # Check for in-progress attempt
        in_progress = self.get_attempt_for_quiz(learner_id, quiz_id)
        if in_progress:
            return True, "Resuming existing attempt"

        return True, "Can start new attempt"

    def submit_answer(
        self,
        attempt_id: str,
        question_id: str,
        selected_option_ids: List[str],
        text_answer: Optional[str] = None
    ) -> QuizAnswer:
        """Submit an answer for a quiz attempt."""
        # Check if answer already exists for this question
        existing = self.db.query(QuizAnswer).filter(
            and_(
                QuizAnswer.attempt_id == attempt_id,
                QuizAnswer.question_id == question_id
            )
        ).first()

        if existing:
            # Update existing answer
            existing.selected_option_ids = selected_option_ids
            existing.text_answer = text_answer
            existing.answered_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(existing)
            return existing

        answer = QuizAnswer(
            attempt_id=attempt_id,
            question_id=question_id,
            selected_option_ids=selected_option_ids,
            text_answer=text_answer,
            answered_at=datetime.utcnow(),
            created_at=datetime.utcnow()
        )
        self.db.add(answer)
        self.db.commit()
        self.db.refresh(answer)
        return answer

    def complete_attempt(
        self,
        attempt_id: str
    ) -> Optional[QuizAttempt]:
        """Complete a quiz attempt and calculate the score."""
        attempt = self.get_attempt_by_id(attempt_id)
        if not attempt or attempt.status != "in_progress":
            return None

        # Calculate score
        total_points = 0
        earned_points = 0
        correct_answers = 0
        total_questions = 0

        answers = self.db.query(QuizAnswer).filter(
            QuizAnswer.attempt_id == attempt_id
        ).all()

        answer_map = {a.question_id: a for a in answers}

        questions = self.db.query(QuizQuestion).filter(
            QuizQuestion.quiz_id == attempt.quiz_id
        ).all()

        for question in questions:
            total_questions += 1
            total_points += question.points

            answer = answer_map.get(question.id)
            if not answer:
                continue

            correct_options = self.db.query(QuizOption).filter(
                and_(
                    QuizOption.question_id == question.id,
                    QuizOption.is_correct == True
                )
            ).all()

            correct_option_ids = set(opt.id for opt in correct_options)
            selected_option_ids = set(answer.selected_option_ids or [])

            if correct_option_ids == selected_option_ids and selected_option_ids:
                earned_points += question.points
                correct_answers += 1

        # Calculate percentage
        score_percentage = (
            (earned_points / total_points * 100) if total_points > 0 else 0
        )

        quiz = self.get_quiz_by_id(attempt.quiz_id)
        passed = score_percentage >= quiz.passing_score if quiz else False

        attempt.score_percentage = score_percentage
        attempt.total_correct = correct_answers
        attempt.total_questions = total_questions
        attempt.status = "graded"
        attempt.completed_at = datetime.utcnow()

        self.db.commit()
        self.db.refresh(attempt)
        return attempt

    def get_attempts_by_learner(
        self,
        learner_id: str,
        quiz_id: Optional[str] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[QuizAttempt]:
        """Get all attempts for a learner, optionally filtered by quiz."""
        query = self.db.query(QuizAttempt).filter(
            QuizAttempt.learner_id == learner_id
        )

        if quiz_id:
            query = query.filter(QuizAttempt.quiz_id == quiz_id)

        return query.order_by(
            desc(QuizAttempt.started_at)
        ).offset(skip).limit(limit).all()

    def get_best_attempt(
        self,
        learner_id: str,
        quiz_id: str
    ) -> Optional[QuizAttempt]:
        """Get the highest-scoring attempt for a learner on a quiz."""
        return self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.learner_id == learner_id,
                QuizAttempt.quiz_id == quiz_id,
                QuizAttempt.status == "graded"
            )
        ).order_by(
            desc(QuizAttempt.score_percentage)
        ).first()

    # Analytics and Statistics Methods

    def get_quiz_statistics(self, quiz_id: str) -> Dict[str, Any]:
        """Get statistics for a specific quiz."""
        attempts = self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.quiz_id == quiz_id,
                QuizAttempt.status == "graded"
            )
        ).all()

        if not attempts:
            return {
                "total_attempts": 0,
                "average_score": 0,
                "pass_rate": 0,
                "average_time_minutes": 0
            }

        quiz = self.get_quiz_by_id(quiz_id)
        passing_score = quiz.passing_score if quiz else 70

        scores = [a.score_percentage for a in attempts]
        completion_times = [
            (a.completed_at - a.started_at).total_seconds() / 60
            for a in attempts if a.completed_at and a.started_at
        ]

        passed = sum(1 for s in scores if s >= passing_score)

        return {
            "total_attempts": len(attempts),
            "unique_attempters": len(set(a.learner_id for a in attempts)),
            "average_score": round(sum(scores) / len(scores), 2),
            "highest_score": max(scores),
            "lowest_score": min(scores),
            "pass_rate": round(passed / len(scores) * 100, 2),
            "passing_score": passing_score,
            "average_time_minutes": round(
                sum(completion_times) / len(completion_times), 2
            ) if completion_times else 0
        }

    def get_learner_quiz_performance(
        self,
        learner_id: str,
        course_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get overall quiz performance for a learner."""
        query = self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.learner_id == learner_id,
                QuizAttempt.status == "graded"
            )
        )

        if course_id:
            query = query.join(Quiz).filter(Quiz.course_id == course_id)

        attempts = query.all()

        if not attempts:
            return {
                "total_quizzes_taken": 0,
                "total_attempts": 0,
                "average_score": 0,
                "quizzes_passed": 0,
                "quizzes_failed": 0
            }

        scores = [a.score_percentage for a in attempts]

        return {
            "total_quizzes_taken": len(set(a.quiz_id for a in attempts)),
            "total_attempts": len(attempts),
            "average_score": round(sum(scores) / len(scores), 2),
            "highest_score": max(scores),
            "lowest_score": min(scores),
            "quizzes_passed": sum(1 for s in scores if s >= 70),
            "quizzes_failed": sum(1 for s in scores if s < 70),
            "total_time_spent_minutes": sum(
                (a.completed_at - a.started_at).total_seconds() / 60
                for a in attempts if a.completed_at and a.started_at
            )
        }

    def get_question_analysis(
        self,
        question_id: str
    ) -> Dict[str, Any]:
        """Get analysis data for a specific question."""
        question = self.db.query(QuizQuestion).filter(
            QuizQuestion.id == question_id
        ).first()

        if not question:
            return {}

        answers = self.db.query(QuizAnswer).filter(
            QuizAnswer.question_id == question_id
        ).all()

        total_answers = len(answers)
        correct_answers = 0
        option_distribution = {}

        options = self.db.query(QuizOption).filter(
            QuizOption.question_id == question_id
        ).all()

        for option in options:
            option_distribution[option.id] = {
                "option_text": option.option_text,
                "is_correct": option.is_correct,
                "count": 0,
                "percentage": 0
            }

        for answer in answers:
            if answer.selected_option_ids:
                for option_id in answer.selected_option_ids:
                    if option_id in option_distribution:
                        option_distribution[option_id]["count"] += 1

                # Check if answer was correct
                correct_ids = set(
                    opt.id for opt in options if opt.is_correct
                )
                if set(answer.selected_option_ids) == correct_ids:
                    correct_answers += 1

        # Calculate percentages
        for option_id in option_distribution:
            if total_answers > 0:
                option_distribution[option_id]["percentage"] = round(
                    option_distribution[option_id]["count"] / total_answers * 100, 2
                )

        return {
            "question_id": question_id,
            "question_text": question.question_text,
            "question_type": question.question_type,
            "points": question.points,
            "total_responses": total_answers,
            "correct_responses": correct_answers,
            "correct_percentage": round(
                correct_answers / total_answers * 100, 2
            ) if total_answers > 0 else 0,
            "option_distribution": option_distribution
        }