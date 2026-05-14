"""
Module routes.

This module provides endpoints for managing course modules.
"""

from typing import Optional

from fastapi import APIRouter, HTTPException

from src.db import database

router = APIRouter()


@router.get("/{module_id}")
async def get_module(module_id: str):
    """Get a module with its topics."""
    module = await database.fetch_one(
        """
        SELECT id, title, description, order_index, estimated_minutes
        FROM modules WHERE id = :module_id
        """,
        {"module_id": module_id},
    )
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")

    topics = await database.fetch_all(
        """
        SELECT id, title, content_type, order_index, estimated_minutes, content
        FROM topics WHERE module_id = :module_id
        ORDER BY order_index
        """,
        {"module_id": module_id},
    )

    return {
        "id": module["id"],
        "title": module["title"],
        "description": module["description"],
        "order_index": module["order_index"],
        "estimated_minutes": module["estimated_minutes"],
        "topics": [
            {
                "id": t["id"],
                "title": t["title"],
                "content_type": t["content_type"],
                "order_index": t["order_index"],
                "estimated_minutes": t["estimated_minutes"],
                "content": t["content"],
            }
            for t in topics
        ],
    }


@router.get("/{module_id}/topics")
async def get_module_topics(module_id: str):
    """Get all topics for a module."""
    module = await database.fetch_one(
        "SELECT id FROM modules WHERE id = :module_id",
        {"module_id": module_id},
    )
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")

    topics = await database.fetch_all(
        """
        SELECT id, title, content_type, order_index, estimated_minutes
        FROM topics WHERE module_id = :module_id
        ORDER BY order_index
        """,
        {"module_id": module_id},
    )

    return {
        "module_id": module_id,
        "topics": [
            {
                "id": t["id"],
                "title": t["title"],
                "content_type": t["content_type"],
                "order_index": t["order_index"],
                "estimated_minutes": t["estimated_minutes"],
            }
            for t in topics
        ],
    }