# Deployment Guide

**Version:** 1.0.0  
**Context:** Panaversity Agent Factory Hackathon IV  
**Last Updated:** January 2026

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Environment Configuration](#environment-configuration)
4. [Local Development](#local-development)
5. [Production Deployment](#production-deployment)
6. [Database Setup](#database-setup)
7. [Content Storage Setup](#content-storage-setup)
8. [Monitoring and Logging](#monitoring-and-logging)
9. [Troubleshooting](#troubleshooting)

---

## Overview

This guide provides comprehensive instructions for deploying the Course Companion FTE application across different environments. The deployment strategy follows a cloud-native approach using managed services for database and storage, while the application code deploys to platform-as-a-service providers for simplicity and reliability.

The deployment architecture consists of several components that work together to deliver the complete application. The backend API deploys to Fly.io, providing containerized compute with automatic scaling. The web frontend deploys to Vercel, leveraging edge caching and optimized builds. PostgreSQL uses Neon or Supabase for managed database services. Content storage uses Cloudflare R2 for cost-effective object storage with zero egress fees. The MCP server deploys alongside the backend for ChatGPT App integration.

---

## Prerequisites

Before beginning deployment, ensure you have all required accounts and credentials in place.

### Required Accounts

You will need accounts with the following services. Fly.io account with API access token for backend deployment. Vercel account connected to your GitHub organization for frontend deployment. Cloudflare account with R2 storage enabled for content storage. Neon or Supabase account for PostgreSQL database. Context7 account for RAG integration (optional for Phase 1).

### Local Tools

Ensure the following tools are installed on your development machine. Git for version control operations. Docker Desktop for building and testing containers. Node.js version 20 or later for frontend development. Python version 3.10 or later for backend development. Terraform (optional) for infrastructure as code deployments.

### Access Tokens

Generate and securely store the following access tokens before beginning deployment. Fly.io API token from the Fly.io dashboard. Vercel authentication token from the Vercel CLI. Cloudflare API token with R2 permissions. Neon or Supabase connection string. Context7 API key (optional).

---

## Environment Configuration

### Environment Variables

Create a `.env` file in the project root with the following configuration. The backend configuration section defines variables for database connections, JWT secrets, and storage credentials. The frontend configuration section defines variables for API URLs and feature flags. The deployment configuration section defines variables for environment-specific settings.

```bash
# ============================================
# Backend Configuration
# ============================================

# Database
DATABASE_URL="postgresql://user:password@ep-xxx.region.neon.tech/main?sslmode=require"

# JWT Authentication
JWT_SECRET_KEY="your-secure-jwt-secret-key-min-32-chars"
JWT_ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Cloudflare R2 Storage
R2_ENDPOINT="https://your-account.r2.cloudflarestorage.com"
R2_ACCESS_KEY="your-r2-access-key"
R2_SECRET_KEY="your-r2-secret-key"
R2_BUCKET_NAME="course-content"

# Context7 Integration (Optional for Phase 1)
CONTEXT7_API_KEY="your-context7-api-key"
CONTEXT7_AGENT_ID="your-agent-id"

# ============================================
# Frontend Configuration
# ============================================

NEXT_PUBLIC_API_URL="https://api.yourdomain.com/api/v1"
NEXT_PUBLIC_APP_NAME="Course Companion FTE"
NEXT_PUBLIC_ENABLE_ANALYTICS="true"

# Auth Configuration
NEXTAUTH_URL="https://yourdomain.com"
NEXTAUTH_SECRET="your-nextauth-secret"

# OAuth Providers (Optional)
GITHUB_ID="your-github-client-id"
GITHUB_SECRET="your-github-client-secret"
GOOGLE_CLIENT_ID="your-google-client-id"
GOOGLE_CLIENT_SECRET="your-google-client-secret"

# ============================================
# Deployment Configuration
# ============================================

ENVIRONMENT="production"
LOG_LEVEL="INFO"
METRICS_ENABLED="true"
```

### Secrets Management

For production deployments, never commit environment variables to version control. Use your deployment platform's secret management system. For Fly.io, use `fly secrets set`. For Vercel, add variables in the project settings. For GitHub Actions, use encrypted secrets.

```bash
# Example: Setting secrets on Fly.io
fly secrets set DATABASE_URL="$DATABASE_URL" \
  JWT_SECRET_KEY="$JWT_SECRET_KEY" \
  R2_ENDPOINT="$R2_ENDPOINT" \
  R2_ACCESS_KEY="$R2_ACCESS_KEY" \
  R2_SECRET_KEY="$R2_SECRET_KEY"
```

---

## Local Development

### Docker Compose Setup

The project includes a Docker Compose configuration for local development with all required services.

```yaml
# docker-compose.yml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: course_companion
      POSTGRES_PASSWORD: course_companion_secret
      POSTGRES_DB: course_companion_dev
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U course_companion"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: "postgresql://course_companion:course_companion_secret@postgres:5432/course_companion_dev"
      R2_ENDPOINT: "${R2_ENDPOINT}"
      R2_ACCESS_KEY: "${R2_ACCESS_KEY}"
      R2_SECRET_KEY: "${R2_SECRET_KEY}"
      R2_BUCKET_NAME: "${R2_BUCKET_NAME}"
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./backend:/app
      - backend_cache:/root/.cache

  mcp-server:
    build:
      context: ./mcp-server
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    environment:
      DATABASE_URL: "postgresql://course_companion:course_companion_secret@postgres:5432/course_companion_dev"
      API_BASE_URL: "http://backend:8000"
    depends_on:
      - backend
    volumes:
      - ./mcp-server:/app

volumes:
  postgres_data:
  redis_data:
  backend_cache:
```

### Starting Local Development

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

### Backend Development

For active backend development, run the FastAPI server directly for hot reloading:

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at `http://localhost:8000` with automatic OpenAPI documentation at `http://localhost:8000/docs`.

### Frontend Development

For active frontend development, run the Next.js development server:

```bash
cd web
npm install
npm run dev
```

The frontend will be available at `http://localhost:3000` with hot module replacement for instant updates.

### MCP Server Development

For active MCP server development:

```bash
cd mcp-server
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m src.server
```

The MCP server will be available at `http://localhost:3000`.

---

## Production Deployment

### Backend Deployment to Fly.io

#### Initial Setup

```bash
# Install Fly.io CLI
curl -L https://fly.io/install.sh | sh

# Authenticate
fly auth login

# Initialize the application
cd backend
fly launch

# Create a volume for persistent data (if needed)
fly volumes create course_data --size 1 --region iad
```

#### Fly.io Configuration

Create a `fly.toml` configuration file:

```toml
app = "course-companion-api"

[build]

[http_service]
  internal_port = 8000
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 0
  processes = ["app"]

[[vm]]
  size = "shared-cpu-1x"
  memory = "1gb"
  cpus = 1
  cpu_kind = "shared"

[checks]
  [checks.health]
    port = 8000
    type = "http"
    interval = "30s"
    timeout = "10s"
    path = "/health"

[metrics]
  port = 9090
  path = "/metrics"

[[services]]
  protocol = "tcp"
  internal_port = 8000

  [[services.ports]]
    port = 443
    handlers = ["tls", "http"]

  [[services.ports]]
    port = 80
    handlers = ["http"]

  [[services.tcp_checks]]
    interval = "15s"
    timeout = "2s"
    grace_period = "1s"
```

#### Deploy Backend

```bash
# Set secrets
fly secrets set DATABASE_URL="$DATABASE_URL" \
  JWT_SECRET_KEY="$JWT_SECRET_KEY" \
  R2_ENDPOINT="$R2_ENDPOINT" \
  R2_ACCESS_KEY="$R2_ACCESS_KEY" \
  R2_SECRET_KEY="$R2_SECRET_KEY" \
  CONTEXT7_API_KEY="$CONTEXT7_API_KEY"

# Deploy
fly deploy

# Check deployment status
fly status

# View logs
fly logs
```

#### Scaling

```bash
# Scale to 2 machines
fly scale count 2

# Check current scale
fly scale show

# Enable auto-scaling
fly machine autoscale set min=1 max=10
```

### Frontend Deployment to Vercel

#### Initial Setup

```bash
# Install Vercel CLI
npm i -g vercel

# Authenticate
vercel login

# Link project
cd web
vercel link
```

#### Vercel Configuration

Create a `vercel.json` configuration file:

```json
{
  "buildCommand": "npm run build",
  "outputDirectory": ".next",
  "framework": "nextjs",
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "https://api.yourdomain.com/api/:path*"
    }
  ],
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {
          "key": "X-Content-Type-Options",
          "value": "nosniff"
        },
        {
          "key": "X-Frame-Options",
          "value": "DENY"
        },
        {
          "key": "X-XSS-Protection",
          "value": "1; mode=block"
        }
      ]
    }
  ]
}
```

#### Deploy Frontend

```bash
# Set environment variables
vercel env add NEXT_PUBLIC_API_URL production
vercel env add NEXT_PUBLIC_APP_NAME production
vercel env add NEXTAUTH_URL production
vercel env add NEXTAUTH_SECRET production

# Deploy to production
vercel --prod

# Deploy to preview
vercel
```

### MCP Server Deployment

The MCP server can deploy alongside the backend on Fly.io:

```bash
cd mcp-server
fly launch --no-deploy
```

Update the `fly.toml` to use a different service port if needed, then deploy with `fly deploy`.

---

## Database Setup

### Neon PostgreSQL Setup

1. Create a new project in the Neon dashboard
2. Configure the database name and user credentials
3. Copy the connection string
4. Add the connection string to your environment variables

```bash
# Example Neon connection string
postgresql://user:password@ep-xxx.region.neon.tech/main?sslmode=require
```

### Supabase PostgreSQL Setup

1. Create a new project in the Supabase dashboard
2. Navigate to Settings > Database
3. Copy the connection string
4. Enable necessary extensions (pgvector for semantic search)

```bash
# Example Supabase connection string
postgresql://postgres:password@project-ref.supabase.co:5432/postgres
```

### Database Migrations

Run migrations after database setup:

```bash
cd backend
alembic upgrade head
```

### Seed Data

Populate the database with sample course content:

```bash
cd backend
python -m seeds.populate_courses
```

---

## Content Storage Setup

### Cloudflare R2 Setup

1. Create a Cloudflare account and enable R2
2. Create an R2 bucket named "course-content"
3. Generate API credentials with R2 permissions
4. Configure CORS for your application domains

### R2 Bucket Structure

Create the following directory structure in your R2 bucket:

```
course-content/
├── ai-agent-development/
│   ├── metadata.json
│   ├── chapters/
│   │   ├── chapter-01.md
│   │   ├── chapter-02.md
│   │   └── quizzes/
│   │       ├── quiz-01.json
│   │       └── quiz-02.json
│   └── assets/
│       ├── images/
│       └── videos/
└── other-courses/
    └── ...
```

### Content Upload

Use the R2 dashboard or AWS CLI to upload content:

```bash
# Configure AWS CLI for R2
export AWS_ACCESS_KEY_ID="your-access-key"
export AWS_SECRET_ACCESS_KEY="your-secret-key"
export R2_ENDPOINT="https://your-account.r2.cloudflarestorage.com"

# Upload a chapter file
aws s3 cp chapter-01.md s3://course-content/ai-agent-development/chapters/ \
  --endpoint-url="$R2_ENDPOINT"
```

---

## Monitoring and Logging

### Health Checks

The backend includes health check endpoints:

- `GET /health` - Basic health check
- `GET /health/ready` - Readiness check including database connectivity
- `GET /health/live` - Liveness check

### Metrics

The backend exposes Prometheus metrics at `/metrics`:

```bash
# View metrics locally
curl http://localhost:8000/metrics
```

Key metrics include request latency histograms, request counts by endpoint, database connection pool metrics, and error rates.

### Logging

Logs are structured JSON for easy parsing and analysis. Configure log levels via the `LOG_LEVEL` environment variable.

```python
# Log output format
{
  "timestamp": "2026-01-26T05:00:00Z",
  "level": "INFO",
  "message": "Request completed",
  "request_id": "req-abc123",
  "method": "GET",
  "path": "/api/v1/chapters/1",
  "status_code": 200,
  "duration_ms": 45.2
}
```

### Distributed Tracing

Configure OpenTelemetry for distributed tracing:

```python
# In backend/app/main.py
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

FastAPIInstrumentor.instrument_app(app)
```

---

## Troubleshooting

### Common Issues

#### Database Connection Failures

If the backend cannot connect to the database, verify the connection string, ensure the database is running, check network connectivity, and confirm SSL requirements.

```bash
# Test database connection
python -c "import asyncio; from app.database.connection import get_db; asyncio.run(get_db())"
```

#### R2 Storage Errors

If content fails to load from R2, verify credentials, check bucket permissions, ensure the file exists at the expected path, and confirm the endpoint URL is correct.

```bash
# Test R2 connection
python -c "from app.storage.r2_client import R2Client; client = R2Client(); print(client.list_objects('course-content')[:5])"
```

#### MCP Server Connectivity

If the ChatGPT App cannot reach the MCP server, verify the server is running, check the server URL configuration, ensure firewall rules allow the connection, and confirm authentication tokens are valid.

```bash
# Test MCP server
curl http://localhost:3000/health
```

### Debug Mode

Enable debug mode for detailed error messages:

```bash
# Backend debug mode
LOG_LEVEL=DEBUG uvicorn app.main:app --reload
```

### Rollback Procedures

If a deployment causes issues, rollback using the following procedures.

For Fly.io backend:

```bash
# List previous releases
fly releases

# Rollback to previous release
fly deploy --image flyio/backend:v1.2.3
```

For Vercel frontend:

```bash
# View deployments
vercel list --prod

# Rollback to previous deployment
vercel rollback --prod
```
