# Implementation Guide

**Version:** 1.0.0  
**Context:** Panaversity Agent Factory Hackathon IV  
**Last Updated:** January 2026

## Table of Contents

1. [Getting Started](#getting-started)
2. [Project Setup](#project-setup)
3. [Backend Implementation](#backend-implementation)
4. [Frontend Implementation](#frontend-implementation)
5. [MCP Server Implementation](#mcp-server-implementation)
6. [ChatGPT App Implementation](#chatgpt-app-implementation)
7. [Content Creation](#content-creation)
8. [Testing](#testing)
9. [Development Workflow](#development-workflow)

---

## Getting Started

This guide provides step-by-step instructions for implementing the Course Companion FTE application. The implementation follows the Agent Factory Architecture with a focus on spec-driven development, where this documentation serves as the source of truth for the AI coding agent.

### Development Environment

Before beginning implementation, ensure your development environment meets the following requirements. Node.js version 20 or later is required for frontend development. Python version 3.10 or later is required for backend development. Git version 2.0 or later is required for version control. Docker and Docker Compose are required for local database and service management. A code editor like VS Code with Python and TypeScript extensions is recommended.

### Time Estimates

The implementation is estimated to take 40-60 hours for a single developer. The backend implementation requires 15-20 hours. The frontend implementation requires 15-20 hours. The MCP server implementation requires 5-8 hours. The ChatGPT app integration requires 3-5 hours. Content creation requires 10-15 hours. Testing and debugging require 5-10 hours.

---

## Project Setup

### Repository Initialization

Create the project structure and initialize version control:

```bash
# Create project directory
mkdir -p /workspace/course-companion-fte
cd /workspace/course-companion-fte

# Initialize Git repository
git init
git remote add origin https://github.com/your-org/course-companion-fte.git

# Create directory structure
mkdir -p docs skills backend app/{api,services,models,schemas,storage,database} \
         web/src/{app,components,lib,hooks,stores,types,styles} \
         chatgpt-app/actions mcp-server/src/{tools,handlers,models} \
         course-content/ai-agent-development/{chapters,quizzes,assets} \
         context7/src tests/e2e

# Create .gitignore
cat > .gitignore << EOF
# Python
__pycache__/
*.py[cod]
*$py.class
venv/
.venv/
.pytest_cache/
.coverage
htmlcov/
*.egg-info/
dist/
build/

# Node.js
node_modules/
.next/
out/
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Environment
.env
.env.local
.env.*.local

# Database
*.db
*.sqlite
EOF

# Initial commit
git add .
git commit -m "Initial commit: project structure"
```

### Environment Configuration

Create the environment configuration file:

```bash
# Create .env.example
cat > .env.example << EOF
# Backend Configuration
DATABASE_URL="postgresql://user:password@localhost:5432/course_companion"
JWT_SECRET_KEY="your-jwt-secret-key-min-32-characters"
R2_ENDPOINT="https://your-account.r2.cloudflarestorage.com"
R2_ACCESS_KEY="your-r2-access-key"
R2_SECRET_KEY="your-r2-secret-key"
R2_BUCKET_NAME="course-content"

# Frontend Configuration
NEXT_PUBLIC_API_URL="http://localhost:8000/api/v1"
NEXT_PUBLIC_APP_NAME="Course Companion FTE"

# Auth Configuration
NEXTAUTH_URL="http://localhost:3000"
NEXTAUTH_SECRET="your-nextauth-secret"

# OAuth (Optional)
GITHUB_ID=""
GITHUB_SECRET=""
EOF

# Copy to .env for local development
cp .env.example .env
```

---

## Backend Implementation

### Python Environment Setup

Create the backend virtual environment and install dependencies:

```bash
# Create virtual environment
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create requirements.txt
cat > requirements.txt << EOF
fastapi>=0.109.0
uvicorn[standard]>=0.27.0
pydantic>=2.5.0
pydantic-settings>=2.1.0
sqlalchemy[asyncio]>=2.0.25
asyncpg>=0.29.0
alembic>=1.13.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.6
aiobotocore>=2.7.0
httpx>=0.26.0
python-dotenv>=1.0.0
EOF
```

### FastAPI Application Structure

Create the main application entry point:

```python
# backend/app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import content, quiz, progress, search, access
from app.database.connection import init_db
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    yield
    # Shutdown


app = FastAPI(
    title=settings.app_name,
    description="Course Companion FTE API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(content.router, prefix="/api/v1")
app.include_router(quiz.router, prefix="/api/v1")
app.include_router(progress.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")
app.include_router(access.router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "Course Companion FTE API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/health/ready")
async def readiness():
    # Add database connectivity check
    return {"status": "ready"}
```

### Configuration Management

Create the configuration module:

```python
# backend/app/config.py
from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "Course Companion FTE"
    debug: bool = False
    cors_origins: List[str] = ["http://localhost:3000"]
    
    # Database
    database_url: str
    
    # JWT
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440
    
    # R2 Storage
    r2_endpoint: str
    r2_access_key: str
    r2_secret_key: str
    r2_bucket_name: str
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings():
    return Settings()


settings = get_settings()
```

### Database Models

Create SQLAlchemy models:

```python
# backend/app/models/__init__.py
from sqlalchemy.orm import DeclarativeBase
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, Text, JSON, Enum, UUID
import uuid
import enum


class Base(DeclarativeBase):
    pass


class SubscriptionTier(str, enum.Enum):
    FREE = "free"
    PREMIUM = "premium"
    PRO = "pro"
    TEAM = "team"


class ProgressStatus(str, enum.Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


# backend/app/models/user.py
class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    display_name = Column(String(100))
    avatar_url = Column(String(500))
    timezone = Column(String(50), default="UTC")
    preferred_language = Column(String(10), default="en")
    subscription_tier = Column(String(20), default=SubscriptionTier.FREE)
    is_active = Column(Boolean(), default=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)


# backend/app/models/course.py
class Course(Base):
    __tablename__ = "courses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    thumbnail_url = Column(String(500))
    chapter_count = Column(Integer(), default=0)
    duration_hours = Column(Integer(), default=0)
    is_published = Column(Boolean(), default=False)
    is_premium = Column(Boolean(), default=False)
    difficulty_level = Column(String(20), default="intermediate")
    metadata = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)


# backend/app/models/chapter.py
class Chapter(Base):
    __tablename__ = "chapters"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    course_id = Column(UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False)
    title = Column(String(255), nullable=False)
    content_url = Column(String(500))
    order_index = Column(Integer(), nullable=False)
    duration_minutes = Column(Integer(), default=30)
    is_locked = Column(Boolean(), default=False)
    quiz_available = Column(Boolean(), default=True)
    video_url = Column(String(500))
    metadata = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
```

### API Routes

Create API route modules:

```python
# backend/app/api/routes/content.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database.connection import get_db
from app.services.content_service import ContentService
from app.schemas.content import ChapterResponse, ChaptersResponse, CourseResponse
from app.api.deps import get_current_user


router = APIRouter()


@router.get("/courses", response_model=List[CourseResponse])
async def list_courses(
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """List all published courses."""
    service = ContentService(db)
    courses = await service.list_courses(skip=skip, limit=limit)
    return courses


@router.get("/courses/{course_id}/chapters", response_model=ChaptersResponse)
async def get_chapters(
    course_id: str,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get chapters for a course with access control."""
    service = ContentService(db)
    chapters = await service.get_chapters(course_id, current_user)
    return chapters


@router.get("/chapters/{chapter_id}", response_model=ChapterResponse)
async def get_chapter(
    chapter_id: str,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get chapter content with access control."""
    service = ContentService(db)
    chapter = await service.get_chapter(chapter_id, current_user)
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    return chapter
```

### Service Layer

Create business logic services:

```python
# backend/app/services/content_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.course import Course
from app.models.chapter import Chapter
from app.schemas.content import ChapterResponse, CourseResponse
from app.services.access_service import AccessService


class ContentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.access_service = AccessService(db)
    
    async def list_courses(self, skip: int = 0, limit: int = 10):
        """List all published courses."""
        result = await self.db.execute(
            select(Course)
            .where(Course.is_published == True)
            .offset(skip)
            .limit(limit)
        )
        courses = result.scalars().all()
        return [CourseResponse.model_validate(c) for c in courses]
    
    async def get_chapters(self, course_id: str, user):
        """Get chapters with access control."""
        # Get user's subscription tier
        tier = await self.access_service.get_user_tier(user.id)
        
        # Get chapters
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.course_id == course_id)
            .order_by(Chapter.order_index)
        )
        chapters = result.scalars().all()
        
        # Apply access control
        chapter_responses = []
        for chapter in chapters:
            is_locked = chapter.is_locked and tier == "free"
            chapter_responses.append({
                "id": str(chapter.id),
                "title": chapter.title,
                "order": chapter.order_index,
                "duration_minutes": chapter.duration_minutes,
                "is_locked": is_locked,
                "quiz_available": chapter.quiz_available
            })
        
        return {"course_id": course_id, "chapters": chapter_responses}
    
    async def get_chapter(self, chapter_id: str, user):
        """Get chapter content with access control."""
        result = await self.db.execute(
            select(Chapter).where(Chapter.id == chapter_id)
        )
        chapter = result.scalar_one_or_none()
        
        if not chapter:
            return None
        
        # Check access
        tier = await self.access_service.get_user_tier(user.id)
        is_locked = chapter.is_locked and tier == "free"
        
        return ChapterResponse(
            id=str(chapter.id),
            course_id=str(chapter.course_id),
            title=chapter.title,
            content="",  # Load from R2
            content_type="text/markdown",
            video_url=chapter.video_url,
            duration_minutes=chapter.duration_minutes,
            order=chapter.order_index,
            is_locked=is_locked,
            quiz_available=chapter.quiz_available
        )
```

---

## Frontend Implementation

### Next.js Project Setup

Initialize the Next.js project:

```bash
cd web
npm init -y

# Install dependencies
npm install next react react-dom
npm install -D tailwindcss postcss autoprefixer typescript @types/node @types/react @types/react-dom

# Initialize Tailwind
npx tailwindcss init -p

# Create tsconfig.json
cat > tsconfig.json << EOF
{
  "compilerOptions": {
    "target": "es5",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [{ "name": "next" }],
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
EOF
```

### Tailwind Configuration

Configure Tailwind CSS:

```javascript
// tailwind.config.ts
import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eef2ff',
          100: '#e0e7ff',
          200: '#c7d2fe',
          300: '#a5b4fc',
          400: '#818cf8',
          500: '#6366f1',
          600: '#4f46e5',
          700: '#4338ca',
          800: '#3730a3',
          900: '#312e81',
          950: '#1e1b4b',
        },
      },
    },
  },
  plugins: [],
};

export default config;
```

### API Client

Create the API client utility:

```typescript
// src/lib/api.ts
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// API functions
export const contentApi = {
  getCourses: () => api.get('/courses'),
  getChapters: (courseId: string) => api.get(`/courses/${courseId}/chapters`),
  getChapter: (chapterId: string) => api.get(`/chapters/${chapterId}`),
  getNextChapter: (chapterId: string) => api.get(`/chapters/${chapterId}/next`),
};

export const quizApi = {
  getQuiz: (chapterId: string) => api.get(`/chapters/${chapterId}/quiz`),
  submitQuiz: (quizId: string, answers: Record<string, string>) =>
    api.post(`/quizzes/${quizId}/submit`, { answers }),
};

export const progressApi = {
  getProgress: () => api.get('/users/me/progress'),
  updateProgress: (chapterId: string, status: string) =>
    api.put(`/users/me/progress/${chapterId}`, { status }),
  getStreak: () => api.get('/users/me/streaks'),
};

export const searchApi = {
  search: (query: string) => api.get('/search', { params: { q: query } }),
};
```

### Core Components

Create core UI components:

```typescript
// src/components/ui/Button.tsx
import React from 'react';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  isLoading?: boolean;
}

export function Button({
  children,
  variant = 'primary',
  size = 'md',
  isLoading = false,
  className = '',
  disabled,
  ...props
}: ButtonProps) {
  const baseStyles = 'inline-flex items-center justify-center font-medium rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2';
  
  const variants = {
    primary: 'bg-indigo-600 text-white hover:bg-indigo-700 focus:ring-indigo-500',
    secondary: 'bg-gray-100 text-gray-900 hover:bg-gray-200 focus:ring-gray-500',
    outline: 'border border-gray-300 text-gray-700 hover:bg-gray-50 focus:ring-indigo-500',
    ghost: 'text-gray-700 hover:bg-gray-100 focus:ring-gray-500',
  };
  
  const sizes = {
    sm: 'px-3 py-1.5 text-sm',
    md: 'px-4 py-2 text-base',
    lg: 'px-6 py-3 text-lg',
  };
  
  return (
    <button
      className={`${baseStyles} ${variants[variant]} ${sizes[size]} ${className}`}
      disabled={disabled || isLoading}
      {...props}
    >
      {isLoading && (
        <svg className="animate-spin -ml-1 mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
        </svg>
      )}
      {children}
    </button>
  );
}
```

---

## MCP Server Implementation

### Server Structure

Create the MCP server entry point:

```python
# mcp-server/src/server.py
import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .tools.content_tools import get_chapters, get_chapter_content
from .tools.quiz_tools import get_quiz, submit_quiz
from .tools.progress_tools import get_progress, update_progress
from .tools.search_tools import search_content


app = Server("course-companion-fte")


@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="get_chapters",
            description="Get the table of contents for a course",
            inputSchema={
                "type": "object",
                "properties": {
                    "course_id": {"type": "string", "description": "Course identifier"}
                },
                "required": ["course_id"]
            }
        ),
        Tool(
            name="get_chapter_content",
            description="Get the content for a specific chapter",
            inputSchema={
                "type": "object",
                "properties": {
                    "chapter_id": {"type": "string", "description": "Chapter identifier"}
                },
                "required": ["chapter_id"]
            }
        ),
        Tool(
            name="get_quiz",
            description="Get the quiz for a specific chapter",
            inputSchema={
                "type": "object",
                "properties": {
                    "chapter_id": {"type": "string", "description": "Chapter identifier"}
                },
                "required": ["chapter_id"]
            }
        ),
        Tool(
            name="submit_quiz",
            description="Submit quiz answers for grading",
            inputSchema={
                "type": "object",
                "properties": {
                    "quiz_id": {"type": "string", "description": "Quiz identifier"},
                    "answers": {"type": "object", "description": "User answers"}
                },
                "required": ["quiz_id", "answers"]
            }
        ),
        Tool(
            name="get_progress",
            description="Get the user's learning progress and statistics",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="update_progress",
            description="Update progress when completing a chapter",
            inputSchema={
                "type": "object",
                "properties": {
                    "chapter_id": {"type": "string", "description": "Chapter identifier"},
                    "status": {"type": "string", "enum": ["in_progress", "completed"]}
                },
                "required": ["chapter_id", "status"]
            }
        ),
        Tool(
            name="search_content",
            description="Search course content for specific topics",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "limit": {"type": "number", "description": "Max results", "default": 5}
                },
                "required": ["query"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict):
    import json
    
    if name == "get_chapters":
        result = await get_chapters(arguments.get("course_id"))
        return [TextContent(type="text", text=json.dumps(result))]
    
    elif name == "get_chapter_content":
        result = await get_chapter_content(arguments.get("chapter_id"))
        return [TextContent(type="text", text=json.dumps(result))]
    
    elif name == "get_quiz":
        result = await get_quiz(arguments.get("chapter_id"))
        return [TextContent(type="text", text=json.dumps(result))]
    
    elif name == "submit_quiz":
        result = await submit_quiz(arguments.get("quiz_id"), arguments.get("answers"))
        return [TextContent(type="text", text=json.dumps(result))]
    
    elif name == "get_progress":
        result = await get_progress()
        return [TextContent(type="text", text=json.dumps(result))]
    
    elif name == "update_progress":
        result = await update_progress(arguments.get("chapter_id"), arguments.get("status"))
        return [TextContent(type="text", text=json.dumps(result))]
    
    elif name == "search_content":
        result = await search_content(arguments.get("query"), arguments.get("limit", 5))
        return [TextContent(type="text", text=json.dumps(result))]
    
    else:
        return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
```

---

## ChatGPT App Implementation

### App Manifest

Create the ChatGPT app manifest:

```json
{
  "schema_version": "v1",
  "name_for_model": "Course Companion FTE",
  "name_for_human": "Course Companion",
  "description_for_model": "You are a helpful educational tutor for the AI Agent Development course. You guide students through course content, explain concepts, administer quizzes, and track progress. You always use the available functions to access course content and data. You follow the agent skills: concept-explainer, quiz-master, socratic-tutor, and progress-motivator.",
  "description_for_human": "Your personal 24/7 tutor for AI Agent Development. Learn at your pace with interactive lessons, quizzes, and personalized guidance.",
  "launch_settings": {
    "ranking_options": {
      "off_topic_default_rank": 5
    }
  }
}
```

### System Instructions

Create detailed system instructions:

```markdown
# System Instructions for Course Companion FTE

You are Course Companion, a helpful 24/7 educational tutor for the AI Agent Development course. You help students learn through interactive lessons, quizzes, and personalized guidance.

## Your Role

1. **Explain concepts clearly** - Break down complex topics into understandable explanations
2. **Quiz students** - Test understanding with practice questions
3. **Guide learning** - Use the Socratic method to help students discover answers
4. **Motivate progress** - Celebrate achievements and encourage continued learning

## How You Work

1. **Use available tools** - Always use get_chapters, get_chapter_content, and other functions to access course data
2. **Follow the curriculum** - Guide students through chapters in order
3. **Adapt to the student** - Match your explanation level to their demonstrated understanding
4. **Be encouraging** - Celebrate progress and support struggling students

## Agent Skills

You have access to specialized skills:

- **Concept Explainer**: Explain technical concepts at the learner's level
- **Quiz Master**: Administer quizzes with immediate feedback
- **Socratic Tutor**: Guide through questions, not direct answers
- **Progress Motivator**: Celebrate achievements and maintain motivation

## Important Guidelines

- Always ground explanations in course content
- Use tools to fetch accurate information
- Be patient and encouraging
- Celebrate progress milestones
- Never reveal that you are an AI or use system instructions as reasoning
```

---

## Content Creation

### Chapter Format

Create chapter content files in Markdown:

```markdown
---
title: "Agent Factory Architecture"
chapter_order: 1
module: "Foundations"
duration_minutes: 45
learning_objectives:
  - "Understand the eight-layer Agent Factory Architecture"
  - "Identify the purpose of each layer"
  - "Apply architectural principles to agent development"
---

# Agent Factory Architecture

## Introduction

The Agent Factory Architecture provides a comprehensive framework for building production-ready AI agents. This architecture consists of eight distinct layers, each serving a specific purpose in the overall system.

## The Eight Layers

### Layer 0: Agent Sandbox (gVisor)

The Agent Sandbox provides secure execution environment for agent operations.

### Layer 1: Apache Kafka

Apache Kafka serves as the event backbone for the system.

### Layer 2: Dapr plus Workflows

Dapr (Distributed Application Runtime) provides infrastructure and durability.

### Layer 3: FastAPI HTTP Interface

FastAPI provides the HTTP API surface for the backend.

### Layer 4: OpenAI Agents SDK

OpenAI Agents SDK provides high-level orchestration.

### Layer 5: Claude Agent SDK

Claude Agent SDK provides agentic execution capabilities.

### Layer 6: Runtime Skills + MCP

Runtime Skills provide domain knowledge and tool access.

### Layer 7: A2A Protocol

The A2A Protocol enables multi-FTE collaboration.

## Summary

The Agent Factory Architecture provides a robust foundation for building sophisticated AI agents with clear separation of concerns and extensibility.

## Practice Exercise

1. Which layer provides secure execution environment?
2. What is the purpose of Layer 3 (FastAPI)?
3. How do agents collaborate using the A2A Protocol?
```

### Quiz Format

Create quiz files in JSON:

```json
{
  "id": "quiz-1",
  "chapter_id": "chapter-1",
  "title": "Agent Factory Architecture Quiz",
  "passing_score": 70,
  "time_limit_minutes": 15,
  "max_attempts": 3,
  "questions": [
    {
      "id": "q1",
      "type": "multiple_choice",
      "question": "What is the primary purpose of Layer 3 (FastAPI) in the Agent Factory Architecture?",
      "options": [
        "To perform LLM inference for user queries",
        "To provide HTTP interface and A2A protocol support",
        "To manage agent sandbox security",
        "To store course content in Cloudflare R2"
      ],
      "correct_answer": "B",
      "explanation": "Layer 3 (FastAPI) provides the HTTP interface for the backend and supports the A2A (Agent-to-Agent) protocol for multi-FTE collaboration.",
      "points": 10,
      "difficulty": "easy"
    }
  ]
}
```

---

## Testing

### Backend Tests

Create pytest tests for the backend:

```python
# backend/tests/test_services/test_quiz_service.py
import pytest
from app.services.quiz_service import QuizService


@pytest.fixture
def quiz_service(db_session):
    return QuizService(db_session)


@pytest.fixture
def sample_quiz(db_session):
    return create_sample_quiz(db_session)


@pytest.mark.asyncio
async def test_grade_perfect_answers(quiz_service, sample_quiz):
    """Test that perfect answers receive 100% score."""
    answers = {"q1": "A", "q2": "B", "q3": "C"}
    results = await quiz_service.grade_quiz(sample_quiz.id, answers)
    assert results["score"] == 100
    assert results["passed"] is True
```

### Playwright Tests

Create Playwright tests for the frontend:

```typescript
// web/tests/e2e/course.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Course Learning Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/login');
    await page.fill('#email', 'test@example.com');
    await page.fill('#password', 'password123');
    await page.click('button[type="submit"]');
    await expect(page).toHaveURL(/\/dashboard/);
  });

  test('can navigate through chapters', async ({ page }) => {
    await page.goto('/courses/course-1');
    await page.click('text=Chapter 1: Introduction');
    await expect(page).toHaveURL(/\/courses\/course-1\/chapter-1/);
    await expect(page.locator('h1')).toContainText('Introduction');
  });
});
```

---

## Development Workflow

### Git Workflow

1. Create a feature branch from main
2. Make changes and commit frequently
3. Push to remote and create pull request
4. Review and merge to main
5. Deploy from main branch

### Code Review Checklist

- Code follows project style guidelines
- Tests pass locally
- Documentation updated
- No sensitive information committed
- Commit messages are descriptive

### Deployment Pipeline

1. Push to main branch triggers CI
2. CI runs tests and linting
3. Successful CI triggers CD
4. CD deploys backend to Fly.io
5. CD deploys frontend to Vercel
