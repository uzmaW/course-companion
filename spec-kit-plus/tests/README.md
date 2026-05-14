# Course Companion Test Suite

This directory contains comprehensive tests for the Course Companion platform, covering backend APIs, MCP server tools, and web application functionality.

## Test Structure

The test suite is organized by component and test type, providing clear separation between unit tests, integration tests, and end-to-end tests. Each component has its own test directory with appropriate test files organized by feature or functionality.

```
tests/
├── README.md                          # This file
├── conftest.py                        # Shared pytest fixtures
├── backend/                           # Backend API tests
│   ├── test_courses.py
│   ├── test_learners.py
│   ├── test_progress.py
│   ├── test_quizzes.py
│   ├── test_auth.py
│   └── test_search.py
├── mcp-server/                        # MCP server tests
│   ├── test_tools/
│   │   ├── test_course_content.py
│   │   ├── test_progress.py
│   │   ├── test_quiz.py
│   │   └── test_learning_support.py
│   └── test_server.py
├── web/                               # Web app tests
│   ├── unit/                          # Jest unit tests
│   │   ├── components/
│   │   └── hooks/
│   ├── integration/                   # Integration tests
│   │   └── api.test.ts
│   └── e2e/                           # Playwright E2E tests
│       ├── courses.spec.ts
│       ├── quiz.spec.ts
│       ├── progress.spec.ts
│       └── auth.spec.ts
└── fixtures/                          # Test data and fixtures
    ├── courses/
    ├── learners/
    └── quizzes/
```

## Running Tests

### Backend Tests

Run backend tests from the backend directory:

```bash
cd backend

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_courses.py -v

# Run specific test
pytest tests/test_courses.py::test_get_course -v

# Run tests by marker
pytest tests/ -m "unit" -v
pytest tests/ -m "integration" -v
pytest tests/ -m "slow" -v
```

### MCP Server Tests

Run MCP server tests from the mcp-server directory:

```bash
cd mcp-server

pytest tests/ -v
pytest tests/ --cov=src --cov-report=html
```

### Web Application Tests

Run web tests from the web directory:

```bash
cd web

# Run unit tests
npm run test

# Run with coverage
npm run test:coverage

# Run E2E tests
npm run e2e

# Run E2E tests with UI
npm run e2e:ui

# Run specific E2E test
npx playwright test tests/e2e/courses.spec.ts
```

## Test Markers

The backend test suite uses pytest markers to categorize tests:

| Marker | Description |
|--------|-------------|
| `@pytest.mark.unit` | Fast unit tests with mocked dependencies |
| `@pytest.mark.integration` | Integration tests requiring database |
| `@pytest.mark.slow` | Tests that take longer to run |
| `@pytest.mark.auth` | Tests requiring authentication |
| `@pytest.mark.parametrize` | Parameterized test cases |

Example:

```python
import pytest

@pytest.mark.unit
def test_course_validation():
    """Unit test for course data validation."""
    pass

@pytest.mark.integration
@pytest.mark.slow
def test_course_creation_flow():
    """Integration test for course creation."""
    pass
```

## Fixtures

The `conftest.py` provides shared fixtures for backend tests:

```python
import pytest
from src.db import database

@pytest.fixture
async def db_session():
    """Provide a database session for tests."""
    async with database.session() as session:
        yield session

@pytest.fixture
async def test_learner():
    """Create a test learner and clean up after."""
    learner = await create_test_learner()
    yield learner
    await cleanup_test_learner(learner.id)

@pytest.fixture
async def auth_token():
    """Generate an authentication token for tests."""
    return await create_test_token()
```

## API Test Examples

### Testing Course Endpoints

```python
import pytest
from httpx import AsyncClient

@pytest.mark.integration
async def test_get_courses(AsyncClient):
    """Test listing courses endpoint."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/v1/courses")
        assert response.status_code == 200
        data = response.json()
        assert "courses" in data
        assert len(data["courses"]) >= 0

@pytest.mark.integration
async def test_create_course(AsyncClient, auth_token):
    """Test creating a new course."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/courses",
            json={
                "title": "Test Course",
                "description": "A test course",
                "difficulty": "beginner",
                "estimated_hours": 5,
            },
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Course"
```

### Testing Quiz Functionality

```python
@pytest.mark.integration
async def test_generate_quiz(AsyncClient, auth_token):
    """Test quiz generation endpoint."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/quizzes/generate",
            json={
                "course_id": "test-course-id",
                "topic_id": "test-topic-id",
                "num_questions": 5,
                "difficulty": "easy",
            },
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "quiz" in data
        assert len(data["quiz"]["questions"]) == 5
```

## Web E2E Test Examples

### Testing Course Catalog

```typescript
import { test, expect } from '@playwright/test';

test.describe('Course Catalog', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/courses');
  });

  test('displays course cards', async ({ page }) => {
    await expect(page.locator('[data-testid="course-card"]')).toHaveCountGreaterThan(0);
  });

  test('filters courses by difficulty', async ({ page }) => {
    await page.selectOption('[data-testid="difficulty-filter"]', 'beginner');
    await expect(page.locator('text=Beginner')).toBeVisible();
  });

  test('search finds courses', async ({ page }) => {
    await page.fill('[data-testid="search-input"]', 'Python');
    await page.click('[data-testid="search-button"]');
    await expect(page.locator('text=Python')).toBeVisible();
  });
});
```

### Testing Quiz Flow

```typescript
test.describe('Quiz', () => {
  test('completes quiz successfully', async ({ page }) => {
    await page.goto('/course/123/quiz/456');

    // Answer all questions
    for (const question of await page.locator('.quiz-question').all()) {
      await question.locator('.option').first().click();
      await question.locator('button:has-text("Next")').click();
    }

    // Verify results page
    await expect(page.locator('text=Quiz Complete')).toBeVisible();
    await expect(page.locator('[data-testid="score"]')).toBeVisible();
  });
});
```

## Test Data Management

### Creating Test Data

Use factory functions to create test data:

```python
from tests.factories import CourseFactory, LearnerFactory, QuizFactory

@pytest.fixture
async def sample_course():
    return await CourseFactory.create(
        title="Test Course",
        difficulty="beginner",
    )

@pytest.fixture
async def sample_quiz(sample_course):
    return await QuizFactory.create(
        course_id=sample_course.id,
        num_questions=10,
    )
```

### Database Seeding

For integration tests, seed the database with test data:

```python
@pytest.fixture(autouse=True)
async def seed_database(db_session):
    """Seed database with test data before each test."""
    await seed_test_data(db_session)
    yield
    await clear_test_data(db_session)
```

## Continuous Integration

Tests are automatically run on every push and pull request through GitHub Actions. The CI pipeline runs linting, type checking, and all tests with coverage reporting.

## Coverage Requirements

| Component | Minimum Coverage |
|-----------|-----------------|
| Backend API | 80% |
| MCP Server | 85% |
| Web Components | 75% |

Coverage reports are generated after each test run and uploaded to GitHub artifacts.

## Performance Testing

For performance benchmarks, use the `@pytest.mark.slow` marker and configure timeouts:

```python
@pytest.mark.slow
def test_response_time():
    """Test that endpoint responds within 200ms."""
    start = time.time()
    response = make_request("/api/v1/courses")
    elapsed = time.time() - start
    assert elapsed < 0.2
```

## Mock External Services

External services like Context7 should be mocked in unit tests:

```python
from unittest.mock import AsyncMock

@pytest.fixture
def mock_context7():
    mock = AsyncMock()
    mock.search.return_value = [
        SearchResult(
            content_id="test-1",
            title="Test Content",
            snippet="Test snippet",
            relevance_score=0.9,
            metadata={},
        )
    ]
    return mock
```

## Best Practices

Write focused tests that verify a single behavior. Use descriptive test names that explain what is being tested. Follow the Arrange-Act-Assert pattern for test structure. Keep tests independent and isolated. Use parametrization for testing multiple inputs. Mock external dependencies in unit tests. Clean up test data after each test. Aim for meaningful assertions, not just checking for success.
