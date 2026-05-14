# Course Companion MCP Server

This Model Context Protocol (MCP) server exposes Course Companion tools and context to Large Language Models like Claude and ChatGPT. It serves as the bridge between LLM capabilities and the Course Companion backend services.

## Overview

The MCP server provides a standardized interface for AI assistants to interact with the Course Companion platform. Through this server, AI models can access course content, track learner progress, generate quizzes, explain concepts, and provide Socratic tutoring—all while maintaining context about the learner's journey and preferences.

The server implements the Model Context Protocol specification, enabling seamless integration with Claude Desktop, ChatGPT interfaces, and any other MCP-compatible client. All tool calls are authenticated and rate-limited to ensure platform stability and user privacy.

## Architecture

The MCP server follows a modular architecture with distinct layers for protocol handling, tool registration, service integration, and context management. The protocol layer handles MCP message parsing, request routing, and response formatting according to the MCP specification. The tool layer exposes registered capabilities as MCP tools with proper parameter schemas and descriptions. The service layer manages connections to backend services including the FastAPI API, Context7 RAG system, and database. The context layer handles conversation state, user preferences, and learning context that persists across interactions.

The server runs as a standalone process that communicates with clients over stdio (for local integration) or HTTP/WebSocket (for remote deployment). Production deployments typically use HTTP with SSE (Server-Sent Events) for real-time tool responses.

## Installation

Clone the repository and navigate to the MCP server directory:

```bash
cd mcp-server
```

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install dependencies:

```bash
pip install -e .
```

Configure environment variables by copying the example environment file and filling in your values:

```bash
cp .env.example .env
```

Start the server in development mode:

```bash
python -m mcp_server.main
```

For production deployment, use the provided Dockerfile:

```bash
docker build -t course-companion-mcp .
docker run -p 8080:8080 course-companion-mcp
```

## Configuration

The MCP server is configured through environment variables. The following table describes all available configuration options:

| Variable | Description | Default |
|----------|-------------|---------|
| MCP_HOST | Host to bind the server to | 0.0.0.0 |
| MCP_PORT | Port to listen on | 8080 |
| MCP_TRANSPORT | Transport protocol (stdio, http, websocket) | http |
| API_BASE_URL | Base URL of the Course Companion API | http://localhost:8000 |
| CONTEXT7_HOST | Context7 RAG service host | http://localhost:8001 |
| DATABASE_URL | PostgreSQL connection string | postgresql://user:pass@localhost/course_companion |
| JWT_SECRET | Secret for JWT token validation | (required) |
| RATE_LIMIT_REQUESTS | Maximum requests per minute | 60 |
| RATE_LIMIT_TOOLS | Maximum calls to paid tools per hour | 100 |
| LOG_LEVEL | Logging verbosity (DEBUG, INFO, WARNING, ERROR) | INFO |

For development, you can use the included `.env.example` file as a template. Never commit the `.env` file to version control.

## Available Tools

The MCP server exposes the following tool categories to connected clients. Each tool is documented with its parameters, return types, and usage examples.

### Course Content Tools

**get_course_content**: Retrieves course material for a specific topic or module. Parameters include course_id (required), module_id (optional), topic_id (optional), and depth (optional, default "standard") which controls how detailed the content returned should be. Returns structured content including objectives, key concepts, examples, and practice exercises.

**search_course_content**: Searches course materials using semantic search powered by Context7. Parameters include query (required, the search query string), course_id (optional, limit search to specific course), limit (optional, default 5, maximum results to return), and filters (optional, dictionary of metadata filters). Returns ranked results with relevance scores and content snippets.

**get_learner_path**: Retrieves the recommended learning path for a course. Parameters include course_id (required) and learner_id (optional, for personalized recommendations). Returns ordered list of modules and topics with estimated completion times and prerequisites.

### Progress Tracking Tools

**get_learner_progress**: Retrieves a learner's progress through a course. Parameters include learner_id (required) and course_id (required). Returns detailed progress including completed modules, current position, time spent, quiz scores, and achievement badges.

**record_lesson_complete**: Records completion of a lesson or module. Parameters include learner_id (required), lesson_id (required), course_id (required), time_spent_seconds (optional), score (optional, for graded assessments), and notes (optional, learner reflections). Returns updated progress and any achievements earned.

**get_leaderboard**: Retrieves course leaderboard for competitive learners. Parameters include course_id (required), time_range (optional, "daily", "weekly", "all_time"), and limit (optional, default 10). Returns ranked list of learners with their progress percentages and points.

### Quiz and Assessment Tools

**generate_quiz**: Creates a quiz for a specific topic or module. Parameters include course_id (required), topic_id (required), num_questions (optional, default 5), difficulty (optional, "easy", "medium", "hard", adaptive), question_types (optional, array of "multiple_choice", "true_false", "short_answer"), and learner_id (optional, for adaptive difficulty). Returns quiz object with questions, options, and correct answers (stored securely, not returned to learner).

**submit_quiz_answer**: Submits an answer to a quiz question. Parameters include quiz_id (required), question_id (required), answer (required), and learner_id (required). Returns whether the answer was correct, explanation, and updated score.

**get_quiz_results**: Retrieves results for a completed quiz. Parameters include quiz_id (required) and learner_id (required). Returns detailed results including all questions, learner answers, correct answers, score, and areas for improvement.

### Learning Support Tools

**explain_concept**: Generates an explanation of a concept at the learner's level. Parameters include concept (required, the concept to explain), learner_id (optional, for personalization), depth (optional, "basic", "intermediate", "advanced"), and format (optional, "text", "examples", "analogy", "all"). Returns personalized explanation with examples appropriate to the learner's level.

**socratic_guidance**: Provides Socratic-style guidance for a problem. Parameters include problem_description (required), current_approach (optional, what the learner has tried), hint_level (optional, 1-5, with 1 being the subtlest hint), and learner_id (optional). Returns progressive hints following Socratic method rather than direct answers.

**get_achievements**: Retrieves learner achievements and badges. Parameters include learner_id (required) and course_id (optional). Returns list of earned achievements with descriptions, dates earned, and any progress toward locked achievements.

### Contextual Memory Tools

**store_conversation_context**: Stores important context from the current conversation. Parameters include learner_id (required), context_type (required, e.g., "learning_preference", "struggle_area", "achievement"), context_data (required, the context to store), and importance (optional, 1-5, default 3). Returns confirmation of storage with context ID.

**get_conversation_context**: Retrieves stored conversation context. Parameters include learner_id (required) and context_type (optional, filter by type). Returns relevant context from previous conversations to personalize current interaction.

## Tool Registration

Tools are registered in the `src/tools/__init__.py` file. Each tool implementation should be in its own module under `src/tools/` following the pattern:

```python
from mcp_server.tools.base import Tool, ToolHandler

class MyToolHandler(ToolHandler):
    async def handle(self, parameters: dict) -> dict:
        # Tool implementation
        pass

my_tool = Tool(
    name="my_tool",
    description="Description of what the tool does",
    parameters={
        "param1": {"type": "string", "description": "..."},
        "param2": {"type": "integer", "description": "..."}
    },
    handler=MyToolHandler()
)
```

All tools must implement proper authentication checks, input validation, error handling, and logging.

## Context7 Integration

The MCP server integrates with Context7 for semantic search and retrieval of course content. Context7 provides the RAG (Retrieval-Augmented Generation) capabilities that ground AI responses in authoritative course materials.

When a tool requests course content search, the MCP server queries Context7 with the appropriate parameters and normalizes the results for tool output. The integration handles caching, relevance scoring, and result formatting automatically.

Configure Context7 connection in your `.env` file:

```
CONTEXT7_HOST=http://localhost:8001
CONTEXTyour-api7_API_KEY=-key
CONTEXT7_INDEX_NAME=course_content
```

## Authentication

The MCP server validates JWT tokens from incoming requests. Tokens should be included in the Authorization header as a Bearer token. The token must include claims for learner_id, permissions, and expiration.

Tokens are issued by the Course Companion backend during user authentication. The MCP server validates tokens against the shared JWT_SECRET and extracts learner context for tool execution.

For development, you can bypass authentication by setting `MCP_AUTH_DISABLED=true`. Never use this in production.

## Rate Limiting

The server implements tiered rate limiting to prevent abuse while allowing normal usage. Free tier users are limited to 60 requests per minute and 100 tool calls to paid features per hour. Premium tier users receive higher limits. Rate limit headers are included in all responses showing current usage and limits.

When rate limits are exceeded, the server returns a 429 status code with a Retry-After header indicating when requests can resume.

## Logging and Monitoring

The MCP server logs all tool calls with timing, parameters, and outcomes. Logs are structured JSON format suitable for log aggregation systems. Configure log level via the LOG_LEVEL environment variable.

For production monitoring, integrate with your observability platform:
- Metrics endpoint: `/metrics` (Prometheus format)
- Health endpoint: `/health`
- Readiness endpoint: `/ready`

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Adding New Tools

1. Create a new handler class in `src/tools/your_tool.py`
2. Register the tool in `src/tools/__init__.py`
3. Add tests in `tests/test_tools.py`
4. Update this documentation

### Code Style

Follow the project's Python style guide (PEP 8, Black formatting). Run formatting and linting:

```bash
black src/ tests/
flake8 src/ tests/
mypy src/
```

## Deployment

### Docker

```bash
docker build -t course-companion-mcp .
docker run -d --name mcp-server \
  -p 8080:8080 \
  -e API_BASE_URL=http://api:8000 \
  -e DATABASE_URL=postgresql://... \
  -e JWT_SECRET=... \
  course-companion-mcp
```

### Kubernetes

Helm charts are available in the `deploy/helm/` directory:

```bash
helm upgrade --install course-companion-mcp ./deploy/helm \
  --set replicaCount=3 \
  --set env.API_BASE_URL=http://api:8000
```

### Scaling

For high traffic deployments:
- Run multiple server instances behind a load balancer
- Use Redis for shared rate limiting state
- Enable HTTP/2 for connection multiplexing
- Consider caching frequent tool responses

## Security Considerations

All tool calls operate within the context of an authenticated learner. Learners can only access their own data and cannot access tools beyond their permission level. The server validates all inputs, sanitizes outputs, and maintains audit logs for compliance purposes.

Never expose the MCP server directly to the public internet. It should only be accessible from trusted clients (Claude Desktop, ChatGPT interfaces) or through a properly secured API gateway with authentication.

## License

MIT License - See the root LICENSE file for details.
