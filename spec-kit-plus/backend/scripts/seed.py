"""Seed script to populate database with sample data."""

import asyncio
import uuid
from datetime import datetime
from src.db.connection import database
from src.config import settings


async def seed():
    await database.connect()

    # --- Course ---
    course_id = str(uuid.uuid4())
    await database.execute("""
        INSERT INTO courses (id, title, description, short_description, thumbnail_url, preview_video_url, difficulty, estimated_hours, tags, is_published, is_featured, language, price, currency, average_rating, review_count, enrollment_count, created_at, updated_at)
        VALUES (:id, :title, :desc, :short_desc, :thumb, :preview, :diff, :hours, :tags, true, false, 'en', 0, 'USD', 0, 0, 0, NOW(), NOW())
    """, {
        "id": course_id,
        "title": "AI Agent Development",
        "desc": "Learn to build intelligent AI agents using Claude Agent SDK and MCP.",
        "short_desc": "Build production-ready AI agents",
        "thumb": "https://example.com/thumb.jpg",
        "preview": "https://example.com/preview.mp4",
        "diff": "intermediate",
        "hours": 20,
        "tags": ["AI", "Agents", "Python", "MCP"],
    })

    # --- Modules and Chapters ---
    modules_data = [
        {"title": "Foundations", "chapters": [
            {"title": "Agent Factory Architecture", "content": "# Agent Factory Architecture\n\nThe Agent Factory Architecture provides a comprehensive framework for building production-ready AI agents.\n\n## The Eight Layers\n\n### Layer 0: Agent Sandbox (gVisor)\nProvides secure execution environment for agent operations.\n\n### Layer 1: Apache Kafka\nServes as the event backbone for the system.\n\n### Layer 2: Dapr + Workflows\nProvides infrastructure and durability for the application.\n\n### Layer 3: FastAPI HTTP Interface\nPrimary interface layer present in all phases.\n\n### Layer 4: OpenAI Agents SDK\nHigh-level orchestration for agent operations.\n\n### Layer 5: Claude Agent SDK\nAgentic execution capabilities.\n\n### Layer 6: Runtime Skills + MCP\nDomain knowledge and tool access.\n\n### Layer 7: A2A Protocol\nMulti-FTE collaboration.", "minutes": 45},
            {"title": "Claude Agent SDK Fundamentals", "content": "# Claude Agent SDK Fundamentals\n\nThe Claude Agent SDK enables building sophisticated AI agents.\n\n## Key Concepts\n- Tools: Functions the agent can call\n- Skills: Procedural knowledge for specific tasks\n- MCP: Model Context Protocol for backend integration\n\n## Getting Started\nInstall the SDK and create your first agent with a simple tool.", "minutes": 60},
            {"title": "Model Context Protocol (MCP)", "content": "# Model Context Protocol (MCP)\n\nMCP enables AI agents to interact with external systems through a standardized protocol.\n\n## How MCP Works\n1. Agent sends a tool call request\n2. MCP server receives and processes it\n3. Tool handler executes the operation\n4. Result is returned to the agent\n\n## Benefits\n- Standardized interface\n- Language agnostic\n- Secure and sandboxed", "minutes": 60},
        ]},
        {"title": "Core Skills", "chapters": [
            {"title": "Building Agent Skills", "content": "# Building Agent Skills\n\nSkills are procedural knowledge files that define how an agent should behave.\n\n## Skill Structure\nEach SKILL.md contains:\n- Metadata (name, triggers)\n- Purpose\n- Workflow\n- Response Templates\n- Key Principles\n- Guardrails\n\n## Best Practices\n- Keep skills focused on one domain\n- Use clear trigger keywords\n- Provide multiple example interactions", "minutes": 50},
            {"title": "Prompt Engineering for Agents", "content": "# Prompt Engineering for Agents\n\nEffective prompts are crucial for agent performance.\n\n## Key Principles\n- Be specific about the task\n- Provide context and examples\n- Define constraints clearly\n- Use structured output formats", "minutes": 45},
            {"title": "Multi-Agent Collaboration", "content": "# Multi-Agent Collaboration\n\nMultiple agents can work together to solve complex problems.\n\n## A2A Protocol\nThe Agent-to-Agent protocol enables:\n- Task delegation between agents\n- Context sharing\n- Result coordination", "minutes": 55},
        ]},
    ]

    for mod_idx, mod in enumerate(modules_data):
        module_id = str(uuid.uuid4())
        await database.execute("""
            INSERT INTO modules (id, course_id, title, description, order_index, created_at, updated_at)
            VALUES (:id, :course_id, :title, :desc, :order, NOW(), NOW())
        """, {
            "id": module_id,
            "course_id": course_id,
            "title": mod["title"],
            "desc": f"Module on {mod['title']}",
            "order": mod_idx + 1,
        })

        for ch_idx, ch in enumerate(mod["chapters"]):
            chapter_id = str(uuid.uuid4())
            await database.execute("""
                INSERT INTO topics (id, module_id, title, content, content_type, order_index, estimated_minutes, keywords, learning_objectives, created_at, updated_at)
                VALUES (:id, :module_id, :title, :content, 'text', :order, :minutes, :keywords, :objectives, NOW(), NOW())
            """, {
                "id": chapter_id,
                "module_id": module_id,
                "title": ch["title"],
                "content": ch["content"],
                "order": ch_idx + 1,
                "minutes": ch["minutes"],
                "keywords": [ch["title"].lower().replace(" ", "_")],
                "objectives": [f"Understand {ch['title'].lower()}"],
            })

            # Create quiz for each chapter
            quiz_id = str(uuid.uuid4())
            await database.execute("""
                INSERT INTO quizzes (id, course_id, topic_id, title, description, difficulty, passing_score, created_at)
                VALUES (:id, :course_id, :topic_id, :title, :desc, 'easy', 70, NOW())
            """, {
                "id": quiz_id,
                "course_id": course_id,
                "topic_id": chapter_id,
                "title": f"{ch['title']} Quiz",
                "desc": f"Test your knowledge of {ch['title']}",
            })

            for q_idx in range(3):
                question_id = str(uuid.uuid4())
                await database.execute("""
                    INSERT INTO questions (id, quiz_id, question_type, question_text, options, correct_answer, explanation, points, order_index, created_at)
                    VALUES (:id, :quiz_id, 'multiple_choice', :text, :options, :correct, :explanation, 10, :order, NOW())
                """, {
                    "id": question_id,
                    "quiz_id": quiz_id,
                    "text": f"Sample question {q_idx + 1} about {ch['title']}?",
                    "options": {"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"},
                    "correct": "A",
                    "explanation": f"This question tests your understanding of {ch['title']}.",
                    "order": q_idx + 1,
                })

    # --- Learner ---
    learner_id = str(uuid.uuid4())
    await database.execute("""
        INSERT INTO learners (id, email, name, password_hash, total_xp, streak_days, created_at, updated_at, last_activity_at)
        VALUES (:id, 'student@example.com', 'Demo Student', :hash, 0, 0, NOW(), NOW(), NOW())
    """, {"id": learner_id, "hash": "$2b$12$dummy_hash_for_demo_purposes_only"})

    await database.execute("""
        INSERT INTO learner_courses (learner_id, course_id, completion_percentage, enrolled_at, last_accessed_at)
        VALUES (:learner_id, :course_id, 0, NOW(), NOW())
    """, {"learner_id": learner_id, "course_id": course_id})

    print(f"Seeded: course={course_id}, learner={learner_id}")
    await database.disconnect()


if __name__ == "__main__":
    asyncio.run(seed())
