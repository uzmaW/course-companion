"""
Course Companion Backend - Main Application Entry Point

This module initializes and configures the FastAPI application,
setting up middleware, routing, and event handlers.
"""

import logging
import os
from contextlib import asynccontextmanager

import structlog
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.config import settings
from src.db.connection import database
from src.api.routes import router as api_router

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    logger_factory=structlog.stdlib.LoggerFactory(),
)

log = structlog.get_logger()


def setup_logging() -> None:
    """Configure logging based on settings."""
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    logging.getLogger().setLevel(log_level)
    log.info("Logging configured", level=settings.LOG_LEVEL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events."""
    # Startup
    log.info("Starting Course Companion Backend", environment=settings.ENVIRONMENT)

    # Load environment variables
    load_dotenv()

    # Connect to database
    await database.connect()
    log.info("Database connection established")

    # Connect to Redis
    from src.db import redis

    try:
        await redis.connect()
        log.info("Redis connection established")
    except Exception as e:
        log.warning("Redis connection failed, caching disabled", error=str(e))

    yield

    # Shutdown
    log.info("Shutting down Course Companion Backend")

    # Close database connection
    await database.disconnect()

    # Close Redis connection
    try:
        await redis.disconnect()
    except Exception:
        pass

    log.info("Backend shutdown complete")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Course Companion API",
        description="API for the Course Companion educational platform",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS.split(",") if settings.CORS_ORIGINS else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(api_router, prefix="/api/v1")

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "version": "0.1.0"}

    # Ready check endpoint
    @app.get("/ready")
    async def ready_check():
        """Check if the service is ready to accept traffic."""
        try:
            # Check database connection
            await database.execute("SELECT 1")
            return {"status": "ready", "database": "connected"}
        except Exception as e:
            return JSONResponse(
                status_code=503,
                content={"status": "not ready", "error": str(e)},
            )

    return app


def main() -> None:
    """Main entry point for running the server."""
    setup_logging()

    app = create_app()

    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.ENVIRONMENT == "development",
        log_level=settings.LOG_LEVEL.lower(),
    )


if __name__ == "__main__":
    main()
