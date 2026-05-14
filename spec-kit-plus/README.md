# Spec-Kit-Plus: Course Companion FTE

**Version:** 1.0.0  
**Context:** Panaversity Agent Factory Hackathon IV  
**Architecture:** Dual-Frontend / Zero-Backend-LLM / Hybrid Intelligence  
**Author:** MiniMax Agent

## Overview

Spec-Kit-Plus is a comprehensive documentation and implementation package for building a Course Companion FTE (Full-Time Equivalent) - a digital educational tutor that operates 24/7 at a fraction of human tutor costs. This repository contains everything needed to build, test, and deploy the Course Companion FTE application following the Agent Factory Architecture principles.

This project embraces the philosophy that "Your Spec is your Source Code." If you can describe the excellence you want, AI can build it. Every component, from database schemas to agent skills, from API endpoints to frontend components, is specified with sufficient detail to enable an AI coding agent to implement the complete application independently.

## Key Features

The Course Companion FTE offers a dual-frontend architecture that provides maximum user reach through both ChatGPT App and Web App interfaces. The system starts with a Zero-Backend-LLM default for cost-efficient, scalable Phase 1 implementation, then selectively adds Hybrid Intelligence for premium features in Phase 2. Four complete agent skills following the Anthropics pattern enable sophisticated educational interactions including concept explanation, quiz administration, Socratic tutoring, and progress motivation. The MCP server integration exposes backend capabilities to the ChatGPT App, while comprehensive documentation and deployment guides ensure production-ready deployment.

## Quick Start

### Prerequisites

Before beginning, ensure you have Node.js 20+ for frontend development, Python 3.10+ for backend implementation, Docker and Docker Compose for local database and service management, a Cloudflare R2 account for content storage, and a PostgreSQL database connection. For Context7 integration, you'll need an Context7 account with API access. For Git server integration, configure your GitHub or GitLab credentials.

### Installation

Clone the repository and initialize the development environment using the following commands:

```bash
# Clone the repository
git clone https://github.com/your-org/spec-kit-plus.git
cd spec-kit-plus

# Install backend dependencies
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Install frontend dependencies
cd ../web
npm install

# Start development services
cd ..
docker-compose up -d
```

## Project Structure

```
spec-kit-plus/
├── README.md                                    # This file
├── docs/                                        # Complete documentation
├── skills/                                      # Agent skills (Anthropics pattern)
├── mcp-server/                                  # MCP server implementation
├── backend/                                    # FastAPI backend
├── web/                                        # Next.js frontend
├── chatgpt-app/                                # ChatGPT app
├── course-content/                            # Sample course content
├── context7/                                  # Context7 RAG integration
├── tests/                                     # Playwright tests
├── .github/                                   # GitHub workflows
├── docker-compose.yml                         # Local development
└── .env.example                               # Environment template
```

## Documentation

### Core Documentation

The documentation directory contains all the technical documentation needed to understand, build, and deploy the Course Companion FTE:

- **[architecture.md](docs/architecture.md)** - Complete system architecture including all 8 layers
- **[api-specification.md](docs/api-specification.md)** - REST API endpoints and schemas
- **[database-schema.md](docs/database-schema.md)** - Database design and relationships
- **[deployment-guide.md](docs/deployment-guide.md)** - Production deployment instructions
- **[cost-analysis.md](docs/cost-analysis.md)** - Detailed cost breakdown by phase
- **[implementation-guide.md](docs/implementation-guide.md)** - Step-by-step development setup

## Agent Skills

The Course Companion FTE includes 4 core agent skills:

1. **concept-explainer** - Explains educational concepts at learner's level
2. **quiz-master** - Administers quizzes with immediate feedback
3. **socratic-tutor** - Guides learning through questions, not answers
4. **progress-motivator** - Celebrates achievements, maintains motivation

Each skill follows the Anthropics SKILL.md pattern with YAML frontmatter, concise instructions, and bundled references.

## MCP Server

The MCP (Model Context Protocol) server exposes backend capabilities to the ChatGPT App:

- `get_chapters` - Get course table of contents
- `get_chapter_content` - Retrieve chapter content
- `get_quiz` - Get quiz for a chapter
- `submit_quiz` - Submit quiz answers for grading
- `get_progress` - Get user progress statistics
- `update_progress` - Update chapter progress
- `search_content` - Search course content
- `check_access` - Verify user access to premium features

## Architecture

### Eight-Layer Architecture

| Layer | Technology | Purpose | Phase |
|-------|-----------|---------|-------|
| L0 | Agent Sandbox (gVisor) | Secure execution | 2+ |
| L1 | Apache Kafka | Event backbone | 2+ |
| L2 | Dapr + Workflows | Infrastructure | 2+ |
| L3 | FastAPI + A2A | HTTP interface | 1+ |
| L4 | OpenAI Agents SDK | Orchestration | 2+ |
| L5 | Claude Agent SDK | Agentic execution | 2+ |
| L6 | Runtime Skills + MCP | Domain knowledge | 1+ |
| L7 | A2A Protocol | Multi-FTE collaboration | 2+ |

### Zero-Backend-LLM Philosophy

In Phase 1, all LLM inference happens in the ChatGPT frontend. The backend is purely deterministic:
- Content APIs serve material verbatim
- Quiz APIs perform mechanical grading
- Progress APIs store/retrieve data
- Access control APIs enforce tiers

This results in near-zero marginal cost per user.

## Course Content

The recommended course topic is **AI Agent Development with Claude Agent SDK and MCP**, aligning with the Agent Factory Architecture being taught.

### Course Structure (12 chapters, 4 modules)

**Module 1: Foundations**
- Chapter 1: Agent Factory Architecture
- Chapter 2: Claude Agent SDK Fundamentals
- Chapter 3: Model Context Protocol (MCP)

**Module 2: Core Skills**
- Chapter 4: Building Agent Skills
- Chapter 5: Prompt Engineering for Agents
- Chapter 6: Multi-Agent Collaboration

**Module 3: Advanced Topics**
- Chapter 7: Hybrid Intelligence Patterns
- Chapter 8: Production Deployment
- Chapter 9: Educational UX Design

**Module 4: Capstone**
- Chapter 10: Building the Course Companion FTE
- Chapter 11: Testing and Quality Assurance
- Chapter 12: Future Directions

## Development

### Running Tests

```bash
# Backend tests
cd backend && pytest tests/

# Frontend tests (Playwright)
cd web && npx playwright install chromium && npx playwright test

# MCP server tests
cd mcp-server && pytest tests/
```

### Local Development

```bash
# Start all services
docker-compose up -d

# Start backend (dev mode)
cd backend && uvicorn app.main:app --reload

# Start frontend (dev mode)
cd web && npm run dev

# Start MCP server
cd mcp-server && python -m mcp_server
```

## Deployment

### Production Deployment

See the [Deployment Guide](docs/deployment-guide.md) for detailed instructions.

**Backend**: Deploy to Fly.io
```bash
cd backend && fly launch && fly deploy
```

**Frontend**: Deploy to Vercel
```bash
cd web && vercel --prod
```

**Database**: Use Neon PostgreSQL or Supabase

**Storage**: Cloudflare R2 for course content

## Cost Analysis

### Phase 1 (Zero-Backend-LLM)
- Cloudflare R2: ~$1/month
- PostgreSQL (Neon): Free - $25/month
- Compute (Fly.io): ~$10/month
- **Total: $15-35/month**

### Phase 2 (Hybrid Intelligence)
- Plus LLM API calls: ~$0.20-0.50/premium user/month
- **Total: Scales with premium users**

### Phase 3 (Full Web App)
- Plus Vercel Pro: $20/month
- Plus database scaling: $25-50/month
- **Total: $65-120/month**

See [Cost Analysis](docs/cost-analysis.md) for detailed breakdown.

## Context7 Integration

The Course Companion FTE integrates with Context7 for intelligent content retrieval and RAG (Retrieval-Augmented Generation) capabilities.

### Ingestion Pipeline
The Context7 ingestion pipeline processes course content files and indexes them for semantic search.

### Search Integration
The search integration allows the agent to query Context7 for relevant content and ground responses in source material.

## Playwright Testing

Comprehensive end-to-end tests using Playwright cover:
- Authentication flows
- Course navigation
- Quiz functionality
- Progress tracking
- Responsive design

Run tests: `cd web && npx playwright test`

## Git Server Integration

GitHub Actions workflows for CI/CD:
- **CI Pipeline**: Linting, unit tests, Docker builds
- **CD Pipeline**: Deploys to Fly.io and Vercel
- **Test Workflow**: Runs complete test suite

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

- Documentation: [docs/](docs/)
- Issues: GitHub Issues
- Discussions: GitHub Discussions

---

**Remember**: "Your Spec is your Source Code." If you can describe the excellence you want, AI can build it.
