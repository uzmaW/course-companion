"""
Quiz Service Module

This module provides business logic for quiz and assessment operations,
including quiz management, attempt handling, answer grading,
and performance analytics for the Course Companion FTE application.
"""

from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from datetime import datetime

from ..repositories import QuizRepository, AchievementRepository
from ..schemas.quiz_schemas import (
    QuizCreateSchema, QuizUpdateSchema, QuizAttemptCreateSchema,
    QuizAnswerSubmitSchema
)


class QuizService:
    """
    Service class for managing quiz and assessment business logic.
    
    This class encapsulates all business operations related to quizzes,
    including quiz creation, attempt management, answer grading,
    and performance tracking for the Course Companion FTE application.
    """
    
    def __init__(self, db: Session):
        """
        Initialize the QuizService with dependencies.
        
        Args:
            db: SQLAlchemy database session.
        """
        self.db = db
        self.quiz_repo = QuizRepository(db)
        self.achievement_repo = AchievementRepository(db)
    
    # Quiz Management Methods
    
    def create_quiz(
        self,
        quiz_data: QuizCreateSchema
    ) -> Dict[str, Any]:
        """
        Create a new quiz.
        
        Args:
            quiz_data: Quiz creation data.
            
        Returns:
            Dictionary containing the created quiz.
        """
        quiz = self.quiz_repo.create_quiz(quiz_data)
        return {
            "success": True,
            "quiz": {
                "id": quiz.id,
                "title": quiz.title,
                "description": quiz.description,
                "quiz_type": quiz.quiz_type,
                "time_limit_minutes": quiz.time_limit_minutes,
                "passing_score": quiz.passing_score,
                "max_attempts": quiz.max_attempts
            }
        }
    
    def get_quiz(self, quiz_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a quiz by ID.
        
        Args:
            quiz_id: The unique identifier of the quiz.
            
        Returns:
            Quiz details if found.
        """
        quiz = self.quiz_repo.get_quiz_by_id(quiz_id)
        if not quiz:
            return None
        
        return {
            "id": quiz.id,
            "title": quiz.title,
            "description": quiz.description,
            "quiz_type": quiz.quiz_type,
            "time_limit_minutes": quiz.time_limit_minutes,
            "passing_score": quiz.passing_score,
            "max_attempts": quiz.max_attempts,
            "shuffle_questions": quiz.shuffle_questions,
            "shuffle_options": quiz.shuffle_options,
            "show_correct_answers": quiz.show_correct_answers,
            "is_active": quiz.is_active
        }
    
    def get_quiz_for_attempt(
        self,
        quiz_id: int,
        learner_id: int
    ) -> Dict[str, Any]:
        """
        Get a quiz ready for a learner to attempt.
        
        Args:
            quiz_id: The unique identifier of the quiz.
            learner_id: The unique identifier of the learner.
            
        Returns:
            Quiz data ready for taking, including questions.
        """
        quiz = self.quiz_repo.get_quiz_by_id(quiz_id)
        if not quiz:
            return {"error": "Quiz not found"}
        
        # Check if learner can attempt
        can_attempt, message = self.quiz_repo.can_attempt_quiz(learner_id, quiz_id)
        if not can_attempt:
            return {"error": message}
        
        # Get questions with options
        questions = self.quiz_repo.get_questions_with_options(quiz_id)
        
        return {
            "quiz_id": quiz.id,
            "title": quiz.title,
            "description": quiz.description,
            "time_limit_minutes": quiz.time_limit_minutes,
            "questions": questions,
            "message": message
        }
    
    def update_quiz(
        self,
        quiz_id: int,
        update_data: QuizUpdateSchema
    ) -> Dict[str, Any]:
        """
        Update a quiz.
        
        Args:
            quiz_id: The unique identifier of the quiz.
            update_data: Fields to update.
            
        Returns:
            Dictionary containing updated quiz.
        """
        quiz = self.quiz_repo.update_quiz(quiz_id, update_data)
        if not quiz:
            return {"success": False, "error": "Quiz not found"}
        
        return {"success": True, "quiz": quiz}
    
    def delete_quiz(self, quiz_id: int) -> Dict[str, Any]:
        """
        Delete a quiz.
        
        Args:
            quiz_id: The unique identifier of the quiz.
            
        Returns:
            Deletion result.
        """
        success = self.quiz_repo.delete_quiz(quiz_id)
        return {"success": success}
    
    # Quiz Question Methods
    
    def add_question(
        self,
        quiz_id: int,
        question_text: str,
        question_type: str,
        points: int = 1,
        explanation: Optional[str] = None,
        order: int = 0,
        options: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Add a question to a quiz.
        
        Args:
            quiz_id: The unique identifier of the quiz.
            question_text: The question text.
            question_type: Type of question.
            points: Points for correct answer.
            explanation: Optional explanation.
            order: Display order.
            options: List of options with is_correct flag.
            
        Returns:
            Dictionary containing the created question.
        """
        question = self.quiz_repo.add_question(
            quiz_id, question_text, question_type, 
            points, explanation, order
        )
        
        if options:
            for idx, option in enumerate(options):
                self.quiz_repo.add_option(
                    question.id,
                    option["option_text"],
                    option.get("is_correct", False),
                    option.get("order", idx)
                )
        
        return {
            "success": True,
            "question_id": question.id
        }
    
    def get_quiz_questions(self, quiz_id: int) -> List[Dict[str, Any]]:
        """
        Get all questions for a quiz.
        
        Args:
            quiz_id: The unique identifier of the quiz.
            
        Returns:
            List of questions with options.
        """
        return self.quiz_repo.get_questions_with_options(quiz_id)
    
    # Quiz Attempt Methods
    
    def start_attempt(
        self,
        learner_id: int,
        quiz_id: int
    ) -> Dict[str, Any]:
        """
        Start a new quiz attempt.
        
        Args:
            learner_id: The unique identifier of the learner.
            quiz_id: The unique identifier of the quiz.
            
        Returns:
            Dictionary containing attempt information.
        """
        # Check if can attempt
        can_attempt, message = self.quiz_repo.can_attempt_quiz(learner_id, quiz_id)
        if not can_attempt:
            return {"success": False, "error": message}
        
        # Get existing in-progress attempt
        existing = self.quiz_repo.get_attempt_for_quiz(learner_id, quiz_id)
        if existing:
            return {
                "success": True,
                "attempt_id": existing.id,
                "message": "Resuming existing attempt",
                "started_at": existing.started_at
            }
        
        # Start new attempt
        attempt = self.quiz_repo.start_attempt(learner_id, quiz_id)
        
        return {
            "success": True,
            "attempt_id": attempt.id,
            "message": "New attempt started",
            "started_at": attempt.started_at
        }
    
    def submit_answer(
        self,
        attempt_id: int,
        question_id: int,
        selected_option_ids: List[int],
        text_answer: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Submit an answer for a quiz attempt.
        
        Args:
            attempt_id: The unique identifier of the attempt.
            question_id: The unique identifier of the question.
            selected_option_ids: List of selected option IDs.
            text_answer: Optional text answer.
            
        Returns:
            Dictionary containing submission result.
        """
        answer = self.quiz_repo.submit_answer(
            attempt_id, question_id, 
            selected_option_ids, text_answer
        )
        
        return {
            "success": True,
            "answer_id": answer.id,
            "answered_at": answer.answered_at
        }
    
    def complete_attempt(
        self,
        attempt_id: int
    ) -> Dict[str, Any]:
        """
        Complete a quiz attempt and grade it.
        
        Args:
            attempt_id: The unique identifier of the attempt.
            
        Returns:
            Dictionary containing graded results.
        """
        attempt = self.quiz_repo.complete_attempt(attempt_id)
        
        if not attempt:
            return {"success": False, "error": "Attempt not found or already completed"}
        
        # Check for achievements
        self._check_quiz_achievements(attempt.learner_id, attempt)
        
        return {
            "success": True,
            "attempt_id": attempt.id,
            "score_percentage": attempt.score_percentage,
            "total_correct": attempt.total_correct,
            "total_questions": attempt.total_questions,
            "passed": attempt.score_percentage >= attempt.quiz.passing_score,
            "completed_at": attempt.completed_at
        }
    
    def _check_quiz_achievements(
        self,
        learner_id: int,
        attempt
    ) -> List[Dict[str, Any]]:
        """
        Check and award quiz-related achievements.
        
        Args:
            learner_id: The unique identifier of the learner.
            attempt: The completed quiz attempt.
            
        Returns:
            List of awarded achievements.
        """
        return self.achievement_repo.check_and_award_achievements(
            learner_id,
            "quiz_completed",
            {
                "quiz_id": attempt.quiz_id,
                "score_percentage": attempt.score_percentage,
                "total_correct": attempt.total_correct
            }
        )
    
    def get_attempt_results(
        self,
        attempt_id: int,
        show_correct_answers: bool = True
    ) -> Dict[str, Any]:
        """
        Get results for a completed attempt.
        
        Args:
            attempt_id: The unique identifier of the attempt.
            show_correct_answers: Whether to show correct answers.
            
        Returns:
            Dictionary containing attempt results.
        """
        attempt = self.quiz_repo.get_attempt_by_id(attempt_id)
        if not attempt:
            return {"error": "Attempt not found"}
        
        quiz = self.quiz_repo.get_quiz_by_id(attempt.quiz_id)
        
        # Get answers with question details
        answers = self.db.query(QuizAnswer).filter(
            QuizAnswer.attempt_id == attempt_id
        ).all()
        
        answer_details = []
        for answer in answers:
            question = self.db.query(QuizQuestion).filter(
                QuizQuestion.id == answer.question_id
            ).first()
            
            if not question:
                continue
            
            options = self.db.query(QuizOption).filter(
                QuizOption.question_id == question.id
            ).all()
            
            correct_options = [opt for opt in options if opt.is_correct]
            selected_options = [
                opt for opt in options 
                if opt.id in (answer.selected_option_ids or [])
            ]
            
            is_correct = (
                set(opt.id for opt in correct_options) ==
                set(opt.id for opt in selected_options)
            ) if selected_options else False
            
            detail = {
                "question_id": question.id,
                "question_text": question.question_text,
                "question_type": question.question_type,
                "points": question.points,
                "is_correct": is_correct,
                "earned_points": question.points if is_correct else 0,
                "selected_options": [
                    {"id": opt.id, "text": opt.option_text}
                    for opt in selected_options
                ]
            }
            
            if show_correct_answers and quiz.show_correct_answers:
                detail["correct_options"] = [
                    {"id": opt.id, "text": opt.option_text}
                    for opt in correct_options
                ]
                detail["explanation"] = question.explanation
            
            answer_details.append(detail)
        
        return {
            "attempt_id": attempt.id,
            "quiz_id": attempt.quiz_id,
            "quiz_title": quiz.title if quiz else None,
            "started_at": attempt.started_at,
            "completed_at": attempt.completed_at,
            "score_percentage": attempt.score_percentage,
            "total_correct": attempt.total_correct,
            "total_questions": attempt.total_questions,
            "passing_score": quiz.passing_score if quiz else 70,
            "passed": attempt.score_percentage >= (quiz.passing_score if quiz else 70),
            "answers": answer_details
        }
    
    def get_learner_attempts(
        self,
        learner_id: int,
        quiz_id: Optional[int] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get all attempts for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            quiz_id: Optional quiz filter.
            limit: Maximum number of attempts.
            
        Returns:
            List of attempt summaries.
        """
        attempts = self.quiz_repo.get_attempts_by_learner(
            learner_id, quiz_id, limit=limit
        )
        
        return [
            {
                "attempt_id": a.id,
                "quiz_id": a.quiz_id,
                "started_at": a.started_at,
                "completed_at": a.completed_at,
                "score_percentage": a.score_percentage,
                "total_correct": a.total_correct,
                "total_questions": a.total_questions,
                "status": a.status
            }
            for a in attempts
        ]
    
    def get_best_attempt(
        self,
        learner_id: int,
        quiz_id: int
    ) -> Optional[Dict[str, Any]]:
        """
        Get the best attempt for a learner on a quiz.
        
        Args:
            learner_id: The unique identifier of the learner.
            quiz_id: The unique identifier of the quiz.
            
        Returns:
            Best attempt details.
        """
        attempt = self.quiz_repo.get_best_attempt(learner_id, quiz_id)
        if not attempt:
            return None
        
        return {
            "attempt_id": attempt.id,
            "score_percentage": attempt.score_percentage,
            "total_correct": attempt.total_correct,
            "completed_at": attempt.completed_at
        }
    
    # Statistics and Analytics Methods
    
    def get_quiz_statistics(self, quiz_id: int) -> Dict[str, Any]:
        """
        Get statistics for a specific quiz.
        
        Args:
            quiz_id: The unique identifier of the quiz.
            
        Returns:
            Dictionary containing quiz statistics.
        """
        return self.quiz_repo.get_quiz_statistics(quiz_id)
    
    def get_learner_quiz_performance(
        self,
        learner_id: int,
        course_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get overall quiz performance for a learner.
        
        Args:
            learner_id: The unique identifier of the learner.
            course_id: Optional course filter.
            
        Returns:
            Dictionary containing performance statistics.
        """
        return self.quiz_repo.get_learner_quiz_performance(learner_id, course_id)
    
    def get_question_analysis(
        self,
        question_id: int
    ) -> Dict[str, Any]:
        """
        Get analysis data for a specific question.
        
        Args:
            question_id: The unique identifier of the question.
            
        Returns:
            Dictionary containing question analysis.
        """
        return self.quiz_repo.get_question_analysis(question_id)
    
    # Quiz by Lesson Methods
    
    def get_quiz_for_lesson(self, lesson_id: int) -> Optional[Dict[str, Any]]:
        """
        Get the quiz associated with a lesson.
        
        Args:
            lesson_id: The unique identifier of the lesson.
            
        Returns:
            Quiz details if found.
        """
        quiz = self.quiz_repo.get_quiz_by_lesson(lesson_id)
        if not quiz:
            return None
        
        return {
            "id": quiz.id,
            "title": quiz.title,
            "description": quiz.description,
            "time_limit_minutes": quiz.time_limit_minutes,
            "passing_score": quiz.passing_score,
            "max_attempts": quiz.max_attempts
        }
    
    def can_take_lesson_quiz(
        self,
        learner_id: int,
        lesson_id: int
    ) -> Dict[str, Any]:
        """
        Check if a learner can take the quiz for a lesson.
        
        Args:
            learner_id: The unique identifier of the learner.
            lesson_id: The unique identifier of the lesson.
            
        Returns:
            Dictionary with permission information.
        """
        quiz = self.quiz_repo.get_quiz_by_lesson(lesson_id)
        if not quiz:
            return {"can_take": False, "reason": "No quiz for this lesson"}
        
        can_attempt, message = self.quiz_repo.can_attempt_quiz(learner_id, quiz.id)
        
        return {
            "can_take": can_attempt,
            "quiz_id": quiz.id,
            "message": message
        }
