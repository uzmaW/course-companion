"""
Shared pytest fixtures for the Course Companion test suite.

This module provides reusable fixtures for backend and MCP server tests,
including database sessions, authentication, and test data factories.
"""

import asyncio
import os
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

# Set test environment
os.environ["ENVIRONMENT"] = "test"
os.environ["JWT_SECRET"] = "test-secret-key-for-testing-only"
os.environ["DATABASE_URL"] = "postgresql+asyncpg://test:test@localhost/test_db"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_session():
    """Provide a database session for tests."""
    from src.db import database

    await database.connect()
    try:
        yield database
    finally:
        await database.disconnect()


@pytest_asyncio.fixture
async def test_learner(db_session) -> dict:
    """Create a test learner and clean up after test."""
    from src.db import database

    learner_id = "test-learner-" + str(id(db_session))
    await database.insert(
        """
        INSERT INTO learners (id, email, name, password_hash, created_at, updated_at)
        VALUES (:id, :email, :name, :hash, NOW(), NOW())
        """,
        {
            "id": learner_id,
            "email": f"test_{learner_id}@example.com",
            "name": "Test Learner",
            "hash": "$2b$12$test_hash_for_testing",
        },
    )

    yield {
        "id": learner_id,
        "email": f"test_{learner_id}@example.com",
        "name": "Test Learner",
    }

    # Cleanup
    try:
        await database.execute(
            "DELETE FROM learners WHERE id = :id",
            {"id": learner_id},
        )
    except Exception:
        pass  # Ignore cleanup errors


@pytest_asyncio.fixture
async def auth_token(test_learner) -> str:
    """Generate an authentication token for tests."""
    from jose import jwt

    from src.config import settings

    token = jwt.encode(
        {
            "sub": test_learner["id"],
            "exp": 9999999999,  # Far future for tests
            "type": "access",
        },
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )
    return token


@pytest_asyncio.fixture
async def sample_course(db_session) -> dict:
    """Create a sample course for testing."""
    from src.db import database

    course_id = "test-course-" + str(id(db_session))
    await database.insert(
        """
        INSERT INTO courses (id, title, description, difficulty, estimated_hours, is_published, created_at, updated_at)
        VALUES (:id, :title, :description, :difficulty, :hours, true, NOW(), NOW())
        """,
        {
            "id": course_id,
            "title": "Test Course",
            "description": "A test course for unit tests",
            "difficulty": "beginner",
            "hours": 5,
        },
    )

    # Create a module
    module_id = "test-module-" + str(id(db_session))
    await database.insert(
        """
        INSERT INTO modules (id, course_id, title, order_index, created_at, updated_at)
        VALUES (:id, :course_id, 'Test Module', 1, NOW(), NOW())
        """,
        {"id": module_id, "course_id": course_id},
    )

    # Create a topic
    topic_id = "test-topic-" + str(id(db_session))
    await database.insert(
        """
        INSERT INTO topics (id, module_id, title, content, content_type, order_index, estimated_minutes, created_at, updated_at)
        VALUES (:id, :module_id, 'Test Topic', 'Test content for the topic.', 'text', 1, 15, NOW(), NOW())
        """,
        {"id": topic_id, "module_id": module_id},
    )

    yield {
        "id": course_id,
        "title": "Test Course",
        "module_id": module_id,
        "topic_id": topic_id,
    }

    # Cleanup
    try:
        await database.execute("DELETE FROM courses WHERE id = :id", {"id": course_id})
    except Exception:
        pass


@pytest_asyncio.fixture
async def authenticated_client(db_session, auth_token) -> AsyncGenerator[AsyncClient, None]:
    """Provide an authenticated HTTP client for API tests."""
    from src.main import create_app

    app = create_app()

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client


@pytest.fixture
def mock_context7_client():
    """Provide a mocked Context7 client."""
    mock = AsyncMock()
    mock.search.return_value = []
    mock.get_content.return_value = None
    mock.health_check.return_value = True
    return mock


@pytest.fixture
def mock_redis_client():
    """Provide a mocked Redis client."""
    mock = AsyncMock()
    mock.get.return_value = None
    mock.set.return_value = None
    mock.exists.return_value = False
    return mock


class LearnerFactory:
    """Factory for creating test learners."""

    @staticmethod
    async def create(**overrides) -> dict:
        from src.db import database

        learner_id = overrides.get("id", "test-learner-" + str(id(database)))
        learner = {
            "id": learner_id,
            "email": overrides.get("email", f"{learner_id}@example.com"),
            "name": overrides.get("name", "Test Learner"),
            "password_hash": overrides.get("password_hash", "$2b$12$test_hash"),
        }

        await database.insert(
            """
            INSERT INTO learners (id, email, name, password_hash, created_at, updated_at)
            VALUES (:id, :email, :name, :hash, NOW(), NOW())
            """,
            {
                "id": learner["id"],
                "email": learner["email"],
                "name": learner["name"],
                "hash": learner["password_hash"],
            },
        )

        return learner


class CourseFactory:
    """Factory for creating test courses."""

    @staticmethod
    async def create(**overrides) -> dict:
        from src.db import database

        course_id = overrides.get("id", "test-course-" + str(id(database)))
        course = {
            "id": course_id,
            "title": overrides.get("title", "Test Course"),
            "description": overrides.get("description", "A test course"),
            "difficulty": overrides.get("difficulty", "beginner"),
            "estimated_hours": overrides.get("estimated_hours", 5),
            "is_published": overrides.get("is_published", True),
        }

        await database.insert(
            """
            INSERT INTO courses (id, title, description, difficulty, estimated_hours, is_published, created_at, updated_at)
            VALUES (:id, :title, :description, :difficulty, :hours, :published, NOW(), NOW())
            """,
            {
                "id": course["id"],
                "title": course["title"],
                "description": course["description"],
                "difficulty": course["difficulty"],
                "hours": course["estimated_hours"],
                "published": course["is_published"],
            },
        )

        return course


class QuizFactory:
    """Factory for creating test quizzes."""

    @staticmethod
    async def create(**overrides) -> dict:
        from src.db import database

        quiz_id = overrides.get("id", "test-quiz-" + str(id(database)))
        quiz = {
            "id": quiz_id,
            "course_id": overrides.get("course_id", "test-course"),
            "topic_id": overrides.get("topic_id", "test-topic"),
            "title": overrides.get("title", "Test Quiz"),
            "num_questions": overrides.get("num_questions", 5),
            "difficulty": overrides.get("difficulty", "easy"),
        }

        await database.insert(
            """
            INSERT INTO quizzes (id, course_id, topic_id, title, difficulty, created_at)
            VALUES (:id, :course_id, :topic_id, :title, :difficulty, NOW())
            """,
            {
                "id": quiz["id"],
                "course_id": quiz["course_id"],
                "topic_id": quiz["topic_id"],
                "title": quiz["title"],
                "difficulty": quiz["difficulty"],
            },
        )

        # Add questions
        for i in range(quiz["num_questions"]):
            question_id = f"{quiz_id}-q{i+1}"
            await database.insert(
                """
                INSERT INTO questions (id, quiz_id, question_type, question_text, options, correct_answer, explanation, points)
                VALUES (:id, :quiz_id, :type, :question, :options, :answer, :explanation, :points)
                """,
                {
                    "id": question_id,
                    "quiz_id": quiz["id"],
                    "type": "multiple_choice",
                    "question": f"Test question {i+1}?",
                    "options": '{"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"}',
                    "answer": "A",
                    "explanation": "Explanation for the answer",
                    "points": 10,
                },
            )

        return quiz


@pytest.fixture
def learner_factory():
    """Provide LearnerFactory for tests."""
    return LearnerFactory()


@pytest.fixture
def course_factory():
    """Provide CourseFactory for tests."""
    return CourseFactory()


@pytest.fixture
def quiz_factory():
    """Provide QuizFactory for tests."""
    return QuizFactory()


def assert_response_success(response):
    """Assert that a response indicates success."""
    assert response.status_code < 400, f"Expected success, got {response.status_code}: {response.text}"


def assert_response_error(response, expected_status=400):
    """Assert that a response indicates an error."""
    assert response.status_code >= expected_status, f"Expected error, got {response.status_code}"
