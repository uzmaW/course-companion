# Course Companion Backend

FastAPI-based backend service for the Course Companion educational platform. This service provides the core API for managing courses, learners, progress tracking, quizzes, and AI-powered learning assistance.

## Architecture

The backend follows a clean architecture pattern with distinct layers for routing, business logic, data access, and models. The API layer handles HTTP requests and responses, converting between JSON and domain models. The service layer contains business logic and coordinates between different parts of the application. The repository layer abstracts database operations, providing a clean interface for data access. The model layer defines the domain models and database schemas.

This architecture enables testability by allowing each layer to be mocked and tested independently. It also supports future scalability by decoupling the HTTP handling from business logic and data access.

## Features

The backend provides comprehensive functionality for course management, including course creation, content organization into modules and topics, and metadata management. Learner management features include registration, authentication, profile management, and preferences. Progress tracking capabilities cover lesson completion recording, time tracking, streak calculation, and achievement management. The quiz system supports quiz generation, answer submission, scoring, and result analysis. AI integration enables concept explanations, Socratic tutoring, and personalized learning recommendations. Context7 integration provides semantic search across course content for grounding AI responses.

## Tech Stack

The backend is built with Python 3.11+ and FastAPI for high-performance async API handling. PostgreSQL serves as the primary database with SQLAlchemy ORM for database operations. Redis handles caching and rate limiting. Pydantic provides data validation and serialization. JWT authentication secures API endpoints. Celery supports background task processing for long-running operations like quiz generation.

## Installation

Clone the repository and navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install dependencies:

```bash
pip install -e ".[dev]"
```

Configure environment variables by copying the example environment file:

```bash
cp .env.example .env
```

Run database migrations:

```bash
alembic upgrade head
```

Start the development server:

```bash
uvicorn src.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`. API documentation is available at `http://localhost:8000/docs`.

## Configuration

The backend is configured through environment variables. The following table describes all available configuration options:

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | PostgreSQL connection string | postgresql://user:pass@localhost/course_companion |
| REDIS_URL | Redis connection string | redis://localhost:6379/0 |
| JWT_SECRET | Secret for JWT token signing | (required) |
| JWT_EXPIRATION_HOURS | Token expiration time in hours | 24 |
| API_HOST | Host to bind the server to | 0.0.0.0 |
| API_PORT | Port to listen on | 8000 |
| CONTEXT7_URL | Context7 RAG service URL | http://localhost:8001 |
| CELERY_BROKER_URL | Celery message broker URL | redis://localhost:6379/1 |
| LOG_LEVEL | Logging verbosity | INFO |
| CORS_ORIGINS | Comma-separated list of allowed CORS origins | * |

## Project Structure

```
backend/
├── src/
│   ├── main.py              # Application entry point
│   ├── config.py            # Configuration management
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── courses.py
│   │   │   ├── learners.py
│   │   │   ├── progress.py
│   │   │   ├── quizzes.py
│   │   │   ├── achievements.py
│   │   │   └── search.py
│   │   └── dependencies.py  # Route dependencies (auth, db session)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py          # Learner/user models
│   │   ├── course.py        # Course, module, topic models
│   │   ├── progress.py      # Progress and completion models
│   │   └── quiz.py          # Quiz and question models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── course_service.py
│   │   ├── progress_service.py
│   │   ├── quiz_service.py
│   │   ├── ai_service.py
│   │   └── context7_service.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── course_repository.py
│   │   ├── learner_repository.py
│   │   └── progress_repository.py
│   └── db/
│       ├── __init__.py
│       ├── connection.py    # Database connection management
│       └── migrations/      # Alembic migrations
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_courses.py
│   ├── test_learners.py
│   ├── test_progress.py
│   └── test_quizzes.py
├── alembic.ini
├── pyproject.toml
└── .env.example
```

## API Endpoints

### Authentication

- `POST /auth/register` - Register a new learner
- `POST /auth/login` - Authenticate and receive JWT token
- `POST /auth/refresh` - Refresh access token
- `POST /auth/logout` - Invalidate token

### Courses

- `GET /courses` - List all courses
- `POST /courses` - Create a new course
- `GET /courses/{course_id}` - Get course details
- `PUT /courses/{course_id}` - Update course
- `DELETE /courses/{course_id}` - Delete course
- `GET /courses/{course_id}/content` - Get course content
- `GET /courses/{course_id}/learning-path` - Get learning path

### Learners

- `GET /learners/{learner_id}` - Get learner profile
- `PUT /learners/{learner_id}` - Update learner profile
- `GET /learners/{learner_id}/progress` - Get learner progress
- `GET /learners/{learner_id}/achievements` - Get learner achievements
- `GET /learners/{learner_id}/activity` - Get recent activity

### Progress

- `POST /learners/{learner_id}/completions` - Record lesson completion
- `GET /courses/{course_id}/leaderboard` - Get course leaderboard
- `GET /learners/{learner_id}/streaks` - Get streak information

### Quizzes

- `POST /quizzes/generate` - Generate a new quiz
- `GET /quizzes/{quiz_id}` - Get quiz details
- `POST /quizzes/{quiz_id}/answers` - Submit quiz answer
- `GET /quizzes/{quiz_id}/results` - Get quiz results
- `GET /quizzes/{quiz_id}/questions` - Get quiz questions

### Search

- `POST /search` - Search across course content
- `GET /search/suggestions` - Get search suggestions

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Code Formatting

```bash
black src/ tests/
isort src/ tests/
flake8 src/ tests/
```

### Type Checking

```bash
mypy src/
```

### Database Migrations

Create a new migration after model changes:

```bash
alembic revision -m "description_of_change"
```

Apply migrations:

```bash
alembic upgrade head
```

## Deployment

### Docker

```bash
docker build -t course-companion-backend .
docker run -d --name backend \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  -e REDIS_URL=redis://... \
  -e JWT_SECRET=... \
  course-companion-backend
```

### Kubernetes

Helm charts are available in the `deploy/helm/` directory:

```bash
helm upgrade --install course-companion-backend ./deploy/helm \
  --set replicaCount=3 \
  --set env.DATABASE_URL=postgresql://...
```

## License

MIT License - See the root LICENSE file for details.
