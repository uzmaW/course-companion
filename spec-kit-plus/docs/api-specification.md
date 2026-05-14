# API Specification

**Version:** 1.0.0  
**Context:** Panaversity Agent Factory Hackathon IV  
**Last Updated:** January 2026

## Table of Contents

1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Content APIs](#content-apis)
4. [Quiz APIs](#quiz-apis)
5. [Progress APIs](#progress-apis)
6. [Search APIs](#search-apis)
7. [Access Control APIs](#access-control-apis)
8. [Error Handling](#error-handling)
9. [Rate Limiting](#rate-limiting)

---

## Overview

The Course Companion FTE provides a RESTful API built with FastAPI that serves as the backbone for both the ChatGPT App and Web App frontends. All API endpoints follow consistent patterns for request/response formatting, authentication, and error handling. The API provides automatic OpenAPI documentation available at `/docs` when running the backend server.

The base URL for all API endpoints is `/api/v1`. All endpoints return JSON responses with consistent structure. Successful responses include a `data` field containing the response payload. Error responses include an `error` field with code, message, and optional details.

### Base Response Format

All API responses follow this structure for successful operations:

```json
{
  "data": {
    // Response payload
  },
  "meta": {
    "request_id": "uuid",
    "timestamp": "2026-01-26T05:00:00Z"
  }
}
```

Error responses follow this structure:

```json
{
  "error": {
    "code": "error_code",
    "message": "Human-readable error message",
    "details": {
      // Additional error context
    }
  },
  "meta": {
    "request_id": "uuid",
    "timestamp": "2026-01-26T05:00:00Z"
  }
}
```

---

## Authentication

All API endpoints except public endpoints require authentication using JWT tokens. Tokens are obtained through the login endpoint and must be included in the Authorization header of subsequent requests.

### Obtaining Tokens

**POST /api/v1/auth/login**

Request body:
```json
{
  "email": "user@example.com",
  "password": "secure_password"
}
```

Response:
```json
{
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 3600,
    "refresh_token": "refresh_token_value"
  }
}
```

### Using Tokens

Include the token in the Authorization header using Bearer scheme:

```
Authorization: Bearer <token>
```

### Token Refresh

**POST /api/v1/auth/refresh**

Request body:
```json
{
  "refresh_token": "refresh_token_value"
}
```

### Protected Endpoints

All endpoints except the following require authentication:
- GET /api/v1/courses (public course listings)
- GET /api/v1/health
- GET /api/v1/docs

---

## Content APIs

Content APIs handle retrieval and navigation of course material stored in Cloudflare R2.

### List Courses

**GET /api/v1/courses**

Query Parameters:
- `page` (integer, default: 1)
- `limit` (integer, default: 10)
- `include_hidden` (boolean, default: false)

Response:
```json
{
  "data": {
    "courses": [
      {
        "id": "course-1",
        "title": "AI Agent Development",
        "description": "Learn to build AI agents with Claude Agent SDK",
        "thumbnail_url": "https://r2.example.com/thumbnails/course-1.jpg",
        "chapter_count": 12,
        "duration_hours": 20,
        "is_published": true,
        "is_premium": false,
        "created_at": "2026-01-01T00:00:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 10,
      "total": 1,
      "total_pages": 1
    }
  }
}
```

### Get Course Details

**GET /api/v1/courses/{course_id}**

Response:
```json
{
  "data": {
    "id": "course-1",
    "title": "AI Agent Development",
    "description": "Learn to build AI agents with Claude Agent SDK",
    "thumbnail_url": "https://r2.example.com/thumbnails/course-1.jpg",
    "chapter_count": 12,
    "duration_hours": 20,
    "is_published": true,
    "is_premium": false,
    "modules": [
      {
        "id": "module-1",
        "title": "Foundations",
        "order": 1,
        "chapters": [
          {
            "id": "chapter-1",
            "title": "Agent Factory Architecture",
            "order": 1,
            "duration_minutes": 45
          }
        ]
      }
    ],
    "created_at": "2026-01-01T00:00:00Z"
  }
}
```

### List Chapters

**GET /api/v1/courses/{course_id}/chapters**

Response:
```json
{
  "data": {
    "course_id": "course-1",
    "chapters": [
      {
        "id": "chapter-1",
        "title": "Agent Factory Architecture",
        "order": 1,
        "duration_minutes": 45,
        "is_locked": false,
        "quiz_available": true
      },
      {
        "id": "chapter-2",
        "title": "Claude Agent SDK Fundamentals",
        "order": 2,
        "duration_minutes": 60,
        "is_locked": false,
        "quiz_available": true
      }
    ]
  }
}
```

### Get Chapter Content

**GET /api/v1/chapters/{chapter_id}**

Response:
```json
{
  "data": {
    "id": "chapter-1",
    "course_id": "course-1",
    "title": "Agent Factory Architecture",
    "content": "# Agent Factory Architecture\n\n...",
    "content_type": "text/markdown",
    "video_url": "https://r2.example.com/videos/chapter-1.mp4",
    "duration_minutes": 45,
    "order": 1,
    "previous_chapter_id": null,
    "next_chapter_id": "chapter-2",
    "is_locked": false,
    "quiz_id": "quiz-1",
    "resources": [
      {
        "id": "resource-1",
        "title": "Architecture Diagram",
        "type": "image",
        "url": "https://r2.example.com/resources/arch-diagram.png"
      }
    ]
  }
}
```

### Navigate Chapters

**GET /api/v1/chapters/{chapter_id}/next**

Response:
```json
{
  "data": {
    "chapter_id": "chapter-2",
    "title": "Claude Agent SDK Fundamentals",
    "is_available": true,
    "is_locked": false
  }
}
```

**GET /api/v1/chapters/{chapter_id}/previous**

Response:
```json
{
  "data": {
    "chapter_id": null,
    "title": null,
    "is_available": false,
    "is_locked": false
  }
}
```

---

## Quiz APIs

Quiz APIs handle retrieval and submission of chapter quizzes with rule-based grading.

### Get Quiz

**GET /api/v1/chapters/{chapter_id}/quiz**

Response:
```json
{
  "data": {
    "id": "quiz-1",
    "chapter_id": "chapter-1",
    "title": "Agent Factory Architecture Quiz",
    "description": "Test your knowledge of the Agent Factory Architecture",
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
        "points": 10,
        "difficulty": "easy"
      },
      {
        "id": "q2",
        "type": "multiple_choice",
        "question": "Which layer is responsible for secure execution environment using gVisor?",
        "options": [
          "Layer 1: Apache Kafka",
          "Layer 0: Agent Sandbox",
          "Layer 2: Dapr + Workflows",
          "Layer 4: OpenAI Agents SDK"
        ],
        "points": 10,
        "difficulty": "easy"
      },
      {
        "id": "q3",
        "type": "true_false",
        "question": "In a Zero-Backend-LLM architecture, the backend performs RAG (Retrieval-Augmented Generation) on course content.",
        "options": ["True", "False"],
        "points": 15,
        "difficulty": "medium"
      }
    ],
    "attempt_count": 0
  }
}
```

### Submit Quiz

**POST /api/v1/quizzes/{quiz_id}/submit**

Request body:
```json
{
  "answers": {
    "q1": "B",
    "q2": "B",
    "q3": "False"
  }
}
```

Response:
```json
{
  "data": {
    "quiz_id": "quiz-1",
    "passed": true,
    "score": 100,
    "total_points": 35,
    "earned_points": 35,
    "correct_count": 3,
    "incorrect_count": 0,
    "results": [
      {
        "question_id": "q1",
        "user_answer": "B",
        "correct_answer": "B",
        "is_correct": true,
        "points_earned": 10,
        "explanation": "Layer 3 (FastAPI) provides the HTTP interface for the backend and supports the A2A (Agent-to-Agent) protocol for multi-FTE collaboration."
      },
      {
        "question_id": "q2",
        "user_answer": "B",
        "correct_answer": "B",
        "is_correct": true,
        "points_earned": 10,
        "explanation": "Layer 0 (Agent Sandbox) provides secure execution environment using gVisor technology."
      },
      {
        "question_id": "q3",
        "user_answer": "False",
        "correct_answer": "False",
        "is_correct": true,
        "points_earned": 15,
        "explanation": "In a Zero-Backend-LLM architecture, the backend does NOT perform any LLM operations including RAG."
      }
    ],
    "attempt_number": 1,
    "completed_at": "2026-01-26T05:30:00Z"
  }
}
```

### Get Quiz Results

**GET /api/v1/quizzes/{quiz_id}/results**

Response:
```json
{
  "data": {
    "quiz_id": "quiz-1",
    "attempts": [
      {
        "attempt_number": 1,
        "score": 100,
        "passed": true,
        "completed_at": "2026-01-26T05:30:00Z"
      }
    ],
    "best_score": 100,
    "total_attempts": 1,
    "is_passed": true
  }
}
```

---

## Progress APIs

Progress APIs handle tracking and retrieval of user learning progress.

### Get User Progress

**GET /api/v1/users/me/progress**

Response:
```json
{
  "data": {
    "user_id": "user-1",
    "courses": [
      {
        "course_id": "course-1",
        "course_title": "AI Agent Development",
        "chapters_completed": 5,
        "total_chapters": 12,
        "completion_percentage": 42,
        "quizzes_passed": 4,
        "quizzes_total": 5,
        "average_quiz_score": 85,
        "time_spent_minutes": 180,
        "started_at": "2026-01-15T00:00:00Z",
        "last_activity_at": "2026-01-26T00:00:00Z"
      }
    ],
    "overall_progress": {
      "total_chapters_completed": 5,
      "total_courses_enrolled": 1,
      "total_courses_completed": 0,
      "total_quizzes_passed": 4,
      "total_time_spent_minutes": 180
    }
  }
}
```

### Update Chapter Progress

**PUT /api/v1/users/me/progress/{chapter_id}**

Request body:
```json
{
  "status": "completed",
  "time_spent_seconds": 2700
}
```

Response:
```json
{
  "data": {
    "chapter_id": "chapter-5",
    "status": "completed",
    "completed_at": "2026-01-26T05:45:00Z",
    "course_completion_percentage": 42
  }
}
```

### Get Streak Information

**GET /api/v1/users/me/streaks**

Response:
```json
{
  "data": {
    "current_streak": 12,
    "longest_streak": 15,
    "total_active_days": 30,
    "last_activity_date": "2026-01-26",
    "streak_protected_until": "2026-01-27T12:00:00Z",
    "streak_history": [
      {
        "date": "2026-01-26",
        "activity_minutes": 45,
        "chapters_completed": 1
      }
    ],
    "milestones": [
      {
        "type": "streak_7",
        "achieved": true,
        "achieved_at": "2026-01-20T00:00:00Z"
      },
      {
        "type": "streak_30",
        "achieved": false,
        "current_progress": 12
      }
    ]
  }
}
```

### Get Activity History

**GET /api/v1/users/me/activity**

Query Parameters:
- `start_date` (string, ISO date)
- `end_date` (string, ISO date)
- `granularity` (string: "daily", "weekly", "monthly")

Response:
```json
{
  "data": {
    "period": {
      "start": "2026-01-01T00:00:00Z",
      "end": "2026-01-26T23:59:59Z"
    },
    "activity": [
      {
        "date": "2026-01-26",
        "chapters_completed": 1,
        "quizzes_completed": 1,
        "time_spent_minutes": 45,
        "xp_earned": 50
      }
    ],
    "totals": {
      "chapters_completed": 5,
      "quizzes_completed": 5,
      "time_spent_minutes": 180,
      "xp_earned": 500
    }
  }
}
```

---

## Search APIs

Search APIs enable content discovery through keyword and semantic search.

### Search Content

**GET /api/v1/search**

Query Parameters:
- `q` (string, required) - Search query
- `course_id` (string) - Filter by course
- `limit` (integer, default: 10) - Maximum results
- `offset` (integer, default: 0) - Pagination offset
- `type` (string) - Filter by content type

Response:
```json
{
  "data": {
    "query": "Agent Factory Architecture layers",
    "total_results": 3,
    "results": [
      {
        "id": "content-1",
        "type": "chapter",
        "title": "Agent Factory Architecture",
        "chapter_id": "chapter-1",
        "course_id": "course-1",
        "snippet": "The Agent Factory Architecture consists of eight distinct layers...",
        "relevance_score": 0.95,
        "highlights": [
          "eight distinct **layers**, each serving a specific **purpose**"
        ]
      },
      {
        "id": "content-2",
        "type": "quiz",
        "title": "Architecture Quiz Question",
        "chapter_id": "chapter-1",
        "course_id": "course-1",
        "snippet": "What is the primary purpose of Layer 3 (FastAPI)?",
        "relevance_score": 0.72,
        "highlights": [
          "primary **purpose** of **Layer 3** (**FastAPI**)"
        ]
      }
    ],
    "suggestions": [
      "Agent Factory Architecture layers",
      "FastAPI HTTP interface",
      "Multi-FTE collaboration"
    ]
  }
}
```

### Get Search Suggestions

**GET /api/v1/search/suggestions**

Query Parameters:
- `q` (string, required) - Partial query
- `limit` (integer, default: 5)

Response:
```json
{
  "data": {
    "suggestions": [
      {
        "text": "Agent Factory Architecture",
        "type": "chapter",
        "chapter_id": "chapter-1"
      },
      {
        "text": "Claude Agent SDK",
        "type": "chapter",
        "chapter_id": "chapter-2"
      }
    ]
  }
}
```

---

## Access Control APIs

Access control APIs handle subscription verification and content gating.

### Check Access

**GET /api/v1/access/check**

Response:
```json
{
  "data": {
    "user_id": "user-1",
    "tier": "premium",
    "features": {
      "all_chapters": true,
      "all_quizzes": true,
      "hybrid_features": true,
      "analytics": false
    },
    "limits": {
      "chapters_accessible": 12,
      "chapters_total": 12,
      "quizzes_accessible": 12,
      "quizzes_total": 12
    },
    "expires_at": null
  }
}
```

### Verify Resource Access

**POST /api/v1/access/verify**

Request body:
```json
{
  "resource_type": "chapter",
  "resource_id": "chapter-4",
  "feature": "premium_content"
}
```

Response:
```json
{
  "data": {
    "has_access": true,
    "resource_type": "chapter",
    "resource_id": "chapter-4"
  }
}
```

### Get Available Features

**GET /api/v1/access/features**

Response:
```json
{
  "data": {
    "tiers": [
      {
        "id": "free",
        "name": "Free",
        "price": 0,
        "features": [
          {
            "id": "first_3_chapters",
            "name": "First 3 Chapters",
            "description": "Access to chapters 1-3",
            "included": true
          },
          {
            "id": "basic_quizzes",
            "name": "Basic Quizzes",
            "description": "Quiz functionality for free chapters",
            "included": true
          }
        ]
      },
      {
        "id": "premium",
        "name": "Premium",
        "price": 9.99,
        "features": [
          {
            "id": "all_chapters",
            "name": "All Chapters",
            "description": "Access to all 12 chapters",
            "included": true
          },
          {
            "id": "all_quizzes",
            "name": "All Quizzes",
            "description": "Full quiz functionality",
            "included": true
          }
        ]
      },
      {
        "id": "pro",
        "name": "Pro",
        "price": 19.99,
        "features": [
          {
            "id": "hybrid_features",
            "name": "Hybrid Intelligence",
            "description": "Adaptive learning and LLM-graded assessments",
            "included": true
          }
        ]
      }
    ]
  }
}
```

---

## Error Handling

The API uses standard HTTP status codes and consistent error response formats.

### HTTP Status Codes

- 200 - Success
- 201 - Created
- 400 - Bad Request
- 401 - Unauthorized
- 403 - Forbidden
- 404 - Not Found
- 422 - Validation Error
- 429 - Rate Limited
- 500 - Internal Server Error

### Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `validation_error` | 400 | Invalid request parameters |
| `unauthorized` | 401 | Missing or invalid token |
| `forbidden` | 403 | Access denied |
| `not_found` | 404 | Resource not found |
| `rate_limited` | 429 | Rate limit exceeded |
| `internal_error` | 500 | Server error |
| `service_unavailable` | 503 | Service temporarily unavailable |

### Error Response Example

```json
{
  "error": {
    "code": "not_found",
    "message": "Chapter with ID 'chapter-999' not found",
    "details": {
      "chapter_id": "chapter-999",
      "searched_in_course": "course-1"
    }
  },
  "meta": {
    "request_id": "req-abc123",
    "timestamp": "2026-01-26T05:00:00Z"
  }
}
```

---

## Rate Limiting

API rate limits are enforced based on subscription tier.

### Rate Limits by Tier

| Tier | Requests/minute | Requests/hour |
|------|-----------------|---------------|
| Free | 60 | 1000 |
| Premium | 120 | 5000 |
| Pro | 240 | 10000 |
| Team | 500 | 50000 |

### Rate Limit Headers

All responses include rate limit headers:

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1640995200
```

### Rate Limit Response

When rate limit is exceeded:

```json
{
  "error": {
    "code": "rate_limited",
    "message": "Rate limit exceeded. Please try again in 30 seconds.",
    "details": {
      "retry_after_seconds": 30
    }
  }
}
```
