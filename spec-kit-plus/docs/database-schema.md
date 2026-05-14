# Database Schema

**Version:** 1.0.0  
**Context:** Panaversity Agent Factory Hackathon IV  
**Last Updated:** January 2026

## Table of Contents

1. [Overview](#overview)
2. [Entity Relationship Diagram](#entity-relationship-diagram)
3. [Table Definitions](#table-definitions)
4. [Indexes and Performance](#indexes-and-performance)
5. [Migrations](#migrations)
6. [Seed Data](#seed-data)

---

## Overview

The Course Companion FTE uses PostgreSQL as its primary database, providing reliable storage for user data, course content, progress tracking, and subscription management. The schema is designed to support the dual-frontend architecture with consistent data access patterns for both the ChatGPT App and Web App.

The database design follows several key principles. Normalization reduces data redundancy while maintaining data integrity. Appropriate denormalization improves query performance for read-heavy workloads. Soft delete support enables data recovery and audit trails. Temporal queries track progress over time for analytics and streak calculations.

### Technology Stack

The database layer uses SQLAlchemy 2.0 with async support for non-blocking database operations. Migrations are managed through Alembic, enabling version-controlled schema changes. Connection pooling is handled by SQLAlchemy with configurable pool sizes. The asyncpg driver provides high-performance PostgreSQL connections.

---

## Entity Relationship Diagram

```mermaid
erDiagram
    USER ||--o{ PROGRESS : tracks
    USER ||--o{ STREAK : has
    USER ||--o{ SUBSCRIPTION : has
    COURSE ||--o{ CHAPTER : contains
    COURSE ||--o{ MODULE : organized_by
    MODULE ||--o{ CHAPTER : contains
    CHAPTER ||--o{ PROGRESS : tracked_in
    CHAPTER ||--o{ QUIZ : has
    CHAPTER ||--o{ CHAPTER_RESOURCE : has
    QUIZ ||--o{ QUESTION : contains
    QUESTION ||--o{ QUESTION_OPTION : has
    PROGRESS ||--o{ QUIZ_ATTEMPT : has
    
    USER {
        uuid id PK
        string email UK
        string hashed_password
        string display_name
        string avatar_url
        string timezone
        string preferred_language
        subscription_tier enum
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }
    
    COURSE {
        uuid id PK
        string title
        string description
        string thumbnail_url
        integer chapter_count
        integer duration_hours
        boolean is_published
        boolean is_premium
        string difficulty_level
        jsonb metadata
        timestamp created_at
        timestamp updated_at
    }
    
    MODULE {
        uuid id PK
        uuid course_id FK
        string title
        string description
        integer order_index
        timestamp created_at
    }
    
    CHAPTER {
        uuid id PK
        uuid course_id FK
        uuid module_id FK
        string title
        string content_url
        integer order_index
        integer duration_minutes
        boolean is_locked
        boolean quiz_available
        string video_url
        jsonb metadata
        timestamp created_at
    }
    
    PROGRESS {
        uuid id PK
        uuid user_id FK
        uuid chapter_id FK
        enum status
        integer time_spent_seconds
        timestamp started_at
        timestamp completed_at
        jsonb metadata
        timestamp created_at
        timestamp updated_at
    }
    
    QUIZ {
        uuid id PK
        uuid chapter_id FK
        string title
        string description
        integer passing_score
        integer time_limit_minutes
        integer max_attempts
        boolean is_active
        timestamp created_at
    }
    
    QUESTION {
        uuid id PK
        uuid quiz_id FK
        string type
        string question_text
        integer points
        string difficulty
        string correct_answer
        string explanation
        jsonb metadata
        integer order_index
    }
    
    QUESTION_OPTION {
        uuid id PK
        uuid question_id FK
        string option_text
        string option_letter
        boolean is_correct
        integer order_index
    }
    
    STREAK {
        uuid id PK
        uuid user_id FK
        integer current_streak
        integer longest_streak
        date last_activity_date
        jsonb streak_history
        timestamp created_at
        timestamp updated_at
    }
    
    SUBSCRIPTION {
        uuid id PK
        uuid user_id FK
        string tier
        string status
        timestamp starts_at
        timestamp expires_at
        jsonb payment_info
        timestamp created_at
        timestamp updated_at
    }
    
    QUIZ_ATTEMPT {
        uuid id PK
        uuid user_id FK
        uuid quiz_id FK
        uuid progress_id FK
        integer score
        boolean passed
        jsonb answers
        integer attempt_number
        timestamp completed_at
        timestamp created_at
    }
    
    CHAPTER_RESOURCE {
        uuid id PK
        uuid chapter_id FK
        string title
        string type
        string url
        integer order_index
        timestamp created_at
    }
```

---

## Table Definitions

### Users Table

The users table stores all user account information including authentication credentials and preferences.

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    display_name VARCHAR(100),
    avatar_url VARCHAR(500),
    timezone VARCHAR(50) DEFAULT 'UTC',
    preferred_language VARCHAR(10) DEFAULT 'en',
    subscription_tier VARCHAR(20) DEFAULT 'free',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_subscription_tier ON users(subscription_tier);
```

### Courses Table

The courses table stores course metadata and configuration.

```sql
CREATE TABLE courses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    thumbnail_url VARCHAR(500),
    chapter_count INTEGER DEFAULT 0,
    duration_hours INTEGER DEFAULT 0,
    is_published BOOLEAN DEFAULT false,
    is_premium BOOLEAN DEFAULT false,
    difficulty_level VARCHAR(20) DEFAULT 'intermediate',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_courses_published ON courses(is_published);
CREATE INDEX idx_courses_premium ON courses(is_premium);
```

### Modules Table

The modules table organizes chapters into logical groupings within courses.

```sql
CREATE TABLE modules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_id UUID NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    order_index INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_module_course FOREIGN KEY (course_id) REFERENCES courses(id)
);

CREATE INDEX idx_modules_course ON modules(course_id);
CREATE INDEX idx_modules_order ON modules(course_id, order_index);
```

### Chapters Table

The chapters table stores chapter content references and metadata.

```sql
CREATE TABLE chapters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_id UUID NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    module_id UUID REFERENCES modules(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    content_url VARCHAR(500),
    order_index INTEGER NOT NULL,
    duration_minutes INTEGER DEFAULT 30,
    is_locked BOOLEAN DEFAULT false,
    quiz_available BOOLEAN DEFAULT true,
    video_url VARCHAR(500),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_chapter_course FOREIGN KEY (course_id) REFERENCES courses(id),
    CONSTRAINT fk_chapter_module FOREIGN KEY (module_id) REFERENCES modules(id)
);

CREATE INDEX idx_chapters_course ON chapters(course_id);
CREATE INDEX idx_chapters_order ON chapters(course_id, order_index);
CREATE INDEX idx_chapters_locked ON chapters(is_locked);
```

### Progress Table

The progress table tracks user progress through chapters.

```sql
CREATE TABLE progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    chapter_id UUID NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
    status VARCHAR(20) DEFAULT 'not_started',
    time_spent_seconds INTEGER DEFAULT 0,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_progress_user FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT fk_progress_chapter FOREIGN KEY (chapter_id) REFERENCES chapters(id),
    UNIQUE(user_id, chapter_id)
);

CREATE INDEX idx_progress_user ON progress(user_id);
CREATE INDEX idx_progress_chapter ON progress(chapter_id);
CREATE INDEX idx_progress_status ON progress(user_id, status);
CREATE INDEX idx_progress_completed ON progress(completed_at);
```

### Quizzes Table

The quizzes table stores quiz configuration for chapters.

```sql
CREATE TABLE quizzes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chapter_id UUID NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    passing_score INTEGER DEFAULT 70,
    time_limit_minutes INTEGER,
    max_attempts INTEGER DEFAULT 3,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_quiz_chapter FOREIGN KEY (chapter_id) REFERENCES chapters(id)
);

CREATE INDEX idx_quizzes_chapter ON quizzes(chapter_id);
CREATE INDEX idx_quizzes_active ON quizzes(is_active);
```

### Questions Table

The questions table stores quiz questions with metadata.

```sql
CREATE TABLE questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    quiz_id UUID NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    type VARCHAR(20) NOT NULL,
    question_text TEXT NOT NULL,
    points INTEGER DEFAULT 10,
    difficulty VARCHAR(20) DEFAULT 'medium',
    correct_answer VARCHAR(500),
    explanation TEXT,
    metadata JSONB DEFAULT '{}',
    order_index INTEGER NOT NULL,
    
    CONSTRAINT fk_question_quiz FOREIGN KEY (quiz_id) REFERENCES quizzes(id)
);

CREATE INDEX idx_questions_quiz ON questions(quiz_id);
CREATE INDEX idx_questions_order ON questions(quiz_id, order_index);
```

### Question Options Table

The question_options table stores multiple choice options for questions.

```sql
CREATE TABLE question_options (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    question_id UUID NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    option_text TEXT NOT NULL,
    option_letter CHAR(1) NOT NULL,
    is_correct BOOLEAN DEFAULT false,
    order_index INTEGER NOT NULL,
    
    CONSTRAINT fk_option_question FOREIGN KEY (question_id) REFERENCES questions(id)
);

CREATE INDEX idx_options_question ON question_options(question_id);
```

### Streaks Table

The streaks table tracks user learning streaks.

```sql
CREATE TABLE streaks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0,
    last_activity_date DATE,
    streak_history JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_streak_user FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE(user_id)
);

CREATE INDEX idx_streaks_user ON streaks(user_id);
```

### Subscriptions Table

The subscriptions table tracks user subscription status.

```sql
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    tier VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL,
    starts_at TIMESTAMP WITH TIME ZONE,
    expires_at TIMESTAMP WITH TIME ZONE,
    payment_info JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_subscription_user FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_subscriptions_user ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(user_id, status);
CREATE INDEX idx_subscriptions_expiry ON subscriptions(expires_at);
```

### Quiz Attempts Table

The quiz_attempts table tracks individual quiz submission attempts.

```sql
CREATE TABLE quiz_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    quiz_id UUID NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    progress_id UUID REFERENCES progress(id) ON DELETE SET NULL,
    score INTEGER,
    passed BOOLEAN,
    answers JSONB DEFAULT '{}',
    attempt_number INTEGER DEFAULT 1,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_attempt_user FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT fk_attempt_quiz FOREIGN KEY (quiz_id) REFERENCES quizzes(id),
    CONSTRAINT fk_attempt_progress FOREIGN KEY (progress_id) REFERENCES progress(id)
);

CREATE INDEX idx_attempts_user ON quiz_attempts(user_id);
CREATE INDEX idx_attempts_quiz ON quiz_attempts(quiz_id);
CREATE INDEX idx_attempts_progress ON quiz_attempts(progress_id);
```

### Chapter Resources Table

The chapter_resources table stores supplementary resources for chapters.

```sql
CREATE TABLE chapter_resources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chapter_id UUID NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL,
    url VARCHAR(500) NOT NULL,
    order_index INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_resource_chapter FOREIGN KEY (chapter_id) REFERENCES chapters(id)
);

CREATE INDEX idx_resources_chapter ON chapter_resources(chapter_id);
```

---

## Indexes and Performance

### Composite Indexes

The following composite indexes optimize common query patterns:

```sql
-- User progress with status filtering
CREATE INDEX idx_progress_user_status ON progress(user_id, status) 
    WHERE status IN ('in_progress', 'completed');

-- Course chapters with order
CREATE INDEX idx_chapters_course_order ON chapters(course_id, order_index);

-- Active subscriptions
CREATE INDEX idx_subscriptions_active ON subscriptions(user_id, status) 
    WHERE status = 'active';
```

### Partial Indexes

Partial indexes improve performance for specific use cases:

```sql
-- Completed progress for analytics
CREATE INDEX idx_progress_completed_at ON progress(completed_at DESC) 
    WHERE status = 'completed';

-- Published courses only
CREATE INDEX idx_courses_published ON courses(is_published, created_at DESC) 
    WHERE is_published = true;
```

### Triggers

Auto-update timestamps on relevant tables:

```sql
CREATE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_courses_updated_at
    BEFORE UPDATE ON courses
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_progress_updated_at
    BEFORE UPDATE ON progress
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

---

## Migrations

### Migration Files Structure

```
backend/app/database/migrations/
├── versions/
│   ├── 001_initial_schema.py
│   ├── 002_add_modules.py
│   └── 003_add_quiz_features.py
├── env.py
├── script.py.mako
└── README.md
```

### Example Migration

```python
# versions/001_initial_schema.py
"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2026-01-01
"""
from alembic import op
import sqlalchemy as sa


def upgrade():
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), nullable=False, primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('display_name', sa.String(100)),
        sa.Column('avatar_url', sa.String(500)),
        sa.Column('timezone', sa.String(50), default='UTC'),
        sa.Column('preferred_language', sa.String(10), default='en'),
        sa.Column('subscription_tier', sa.String(20), default='free'),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'))
    )
    
    # Create indexes
    op.create_index('idx_users_email', 'users', ['email'])
    op.create_index('idx_users_subscription_tier', 'users', ['subscription_tier'])


def downgrade():
    op.drop_table('users')
```

---

## Seed Data

### Sample Course Data

```python
# seeds/sample_course.py
SAMPLE_COURSE = {
    "id": "course-ai-agent-dev",
    "title": "AI Agent Development with Claude Agent SDK",
    "description": "Learn to build intelligent AI agents using the Claude Agent SDK and Model Context Protocol. Master the Agent Factory Architecture and create production-ready digital tutors.",
    "thumbnail_url": "https://r2.example.com/thumbnails/ai-agent-dev.jpg",
    "chapter_count": 12,
    "duration_hours": 20,
    "is_published": True,
    "is_premium": False,
    "difficulty_level": "intermediate",
    "modules": [
        {
            "id": "module-1",
            "title": "Foundations",
            "description": "Core concepts and architecture",
            "order": 1,
            "chapters": [
                {
                    "id": "chapter-1",
                    "title": "Agent Factory Architecture",
                    "order": 1,
                    "duration_minutes": 45,
                    "is_locked": False,
                    "content_url": "course-content/ai-agent-dev/chapters/chapter-01.md",
                    "quiz_available": True
                },
                {
                    "id": "chapter-2",
                    "title": "Claude Agent SDK Fundamentals",
                    "order": 2,
                    "duration_minutes": 60,
                    "is_locked": False,
                    "content_url": "course-content/ai-agent-dev/chapters/chapter-02.md",
                    "quiz_available": True
                },
                {
                    "id": "chapter-3",
                    "title": "Model Context Protocol (MCP)",
                    "order": 3,
                    "duration_minutes": 60,
                    "is_locked": False,
                    "content_url": "course-content/ai-agent-dev/chapters/chapter-03.md",
                    "quiz_available": True
                }
            ]
        },
        # Additional modules...
    ]
}
```

### Sample Quiz Data

```python
# seeds/sample_quiz.py
SAMPLE_QUIZ = {
    "id": "quiz-1",
    "chapter_id": "chapter-1",
    "title": "Agent Factory Architecture Quiz",
    "description": "Test your knowledge of the Agent Factory Architecture layers and concepts.",
    "passing_score": 70,
    "time_limit_minutes": 15,
    "max_attempts": 3,
    "questions": [
        {
            "id": "q1",
            "type": "multiple_choice",
            "question": "What is the primary purpose of Layer 3 (FastAPI) in the Agent Factory Architecture?",
            "points": 10,
            "difficulty": "easy",
            "correct_answer": "B",
            "explanation": "Layer 3 (FastAPI) provides the HTTP interface for the backend and supports the A2A (Agent-to-Agent) protocol for multi-FTE collaboration.",
            "options": [
                {"letter": "A", "text": "To perform LLM inference for user queries"},
                {"letter": "B", "text": "To provide HTTP interface and A2A protocol support"},
                {"letter": "C", "text": "To manage agent sandbox security"},
                {"letter": "D", "text": "To store course content in Cloudflare R2"}
            ]
        }
    ]
}
```
