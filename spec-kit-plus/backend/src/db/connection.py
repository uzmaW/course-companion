"""
Database connection and session management.

This module provides async database connectivity using SQLAlchemy
with asyncpg for PostgreSQL. It handles connection pooling,
session management, and transaction control.
"""

import logging
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator, Dict, List, Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from src.config import settings

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""

    pass


class Database:
    """Database connection manager."""

    def __init__(self):
        self.engine: Optional[AsyncEngine] = None
        self.session_factory: Optional[async_sessionmaker[AsyncSession]] = None
        self._connected = False

    async def connect(self) -> None:
        """Establish database connection and create session factory."""
        if self._connected:
            return

        self.engine = create_async_engine(
            settings.database_url_async,
            pool_size=settings.DATABASE_POOL_SIZE,
            max_overflow=settings.DATABASE_MAX_OVERFLOW,
            echo=settings.DEBUG,
            pool_pre_ping=True,
        )

        self.session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )

        self._connected = True
        logger.info("Database engine created", url=settings.DATABASE_URL[:50] + "...")

    async def disconnect(self) -> None:
        """Close database connection."""
        if self.engine:
            await self.engine.dispose()
            self._connected = False
            logger.info("Database connection closed")

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get a database session."""
        if not self.session_factory:
            raise RuntimeError("Database not connected. Call connect() first.")

        async with self.session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """Context manager for database sessions."""
        async with self.session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    async def execute(
        self,
        query: str,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Execute a raw SQL query."""
        async with self.session() as session:
            result = await session.execute(text(query), parameters)
            if result.returns_rows:
                return result.fetchall()
            return None

    async def execute_one(
        self,
        query: str,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Execute a raw SQL query and return one result."""
        async with self.session() as session:
            result = await session.execute(text(query), parameters)
            return result.fetchone()

    async def scalar(
        self,
        query: str,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Execute a query and return a scalar value."""
        async with self.session() as session:
            result = await session.execute(text(query), parameters)
            return result.scalar()

    async def fetch_all(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Any]:
        """Fetch all rows from a query."""
        async with self.session() as session:
            result = await session.execute(text(query), parameters)
            return result.fetchall()

    async def fetch_one(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> Any:
        """Fetch one row from a query."""
        async with self.session() as session:
            result = await session.execute(text(query), parameters)
            return result.fetchone()

    async def insert(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> Any:
        """Execute an insert query and return the inserted row."""
        async with self.session() as session:
            result = await session.execute(text(query), parameters)
            await session.commit()
            return result.fetchone()

    async def update(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> int:
        """Execute an update query and return the number of affected rows."""
        async with self.session() as session:
            result = await session.execute(text(query), parameters)
            await session.commit()
            return result.rowcount

    async def delete(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> int:
        """Execute a delete query and return the number of affected rows."""
        async with self.session() as session:
            result = await session.execute(text(query), parameters)
            await session.commit()
            return result.rowcount

    async def health_check(self) -> bool:
        """Check database connectivity."""
        try:
            await self.execute("SELECT 1")
            return True
        except Exception as e:
            logger.error("Database health check failed", error=str(e))
            return False


# Global database instance
database = Database()


class RedisClient:
    """Redis client for caching and rate limiting."""

    def __init__(self):
        self.client = None
        self._connected = False

    async def connect(self) -> None:
        """Establish Redis connection."""
        try:
            import redis.asyncio as redis

            self.client = redis.from_url(
                settings.REDIS_URL,
                db=settings.REDIS_DB,
                decode_responses=True,
            )
            await self.client.ping()
            self._connected = True
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning("Redis connection failed", error=str(e))
            self._connected = False

    async def disconnect(self) -> None:
        """Close Redis connection."""
        if self.client:
            await self.client.close()
            self._connected = False
            logger.info("Redis connection closed")

    async def get(self, key: str) -> Optional[str]:
        """Get a value from Redis."""
        if not self._connected:
            return None
        return await self.client.get(key)

    async def set(
        self,
        key: str,
        value: str,
        expire_seconds: Optional[int] = None,
    ) -> None:
        """Set a value in Redis."""
        if not self._connected:
            return
        await self.client.set(key, value, ex=expire_seconds)

    async def delete(self, key: str) -> None:
        """Delete a key from Redis."""
        if not self._connected:
            return
        await self.client.delete(key)

    async def exists(self, key: str) -> bool:
        """Check if a key exists in Redis."""
        if not self._connected:
            return False
        return await self.client.exists(key) > 0

    async def incr(self, key: str) -> int:
        """Increment a value in Redis."""
        if not self._connected:
            return 0
        return await self.client.incr(key)

    async def expire(self, key: str, seconds: int) -> bool:
        """Set expiration on a key."""
        if not self._connected:
            return False
        return await self.client.expire(key, seconds)

    async def lpush(self, key: str, *values: str) -> int:
        """Push values to the left of a list."""
        if not self._connected:
            return 0
        return await self.client.lpush(key, *values)

    async def lrange(self, key: str, start: int, end: int) -> List[str]:
        """Get a range of values from a list."""
        if not self._connected:
            return []
        return await self.client.lrange(key, start, end)

    async def zadd(self, key: str, mapping: Dict[str, float]) -> int:
        """Add members to a sorted set."""
        if not self._connected:
            return 0
        return await self.client.zadd(key, mapping)

    async def zrevrange(
        self,
        key: str,
        start: int,
        end: int,
        withscores: bool = False,
    ) -> List[Any]:
        """Get a range of members from a sorted set in reverse order."""
        if not self._connected:
            return []
        return await self.client.zrevrange(key, start, end, withscores=withscores)

    async def zremrangebyrank(self, key: str, min_rank: int, max_rank: int) -> int:
        """Remove members from a sorted set by rank."""
        if not self._connected:
            return 0
        return await self.client.zremrangebyrank(key, min_rank, max_rank)


# Global Redis instance
redis = RedisClient()
