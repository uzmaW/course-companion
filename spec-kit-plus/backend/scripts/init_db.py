"""
Database initialization script for Course Companion.

This script creates all database tables and seeds initial data.
Run with: python scripts/init_db.py
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.db.connection import database
from src.config import settings


async def create_tables():
    """Create all database tables."""
    print("Creating database tables...")

    # Create learners table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS learners (
            id VARCHAR(36) PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            password_hash VARCHAR(255),
            bio TEXT,
            avatar_url VARCHAR(500),
            timezone VARCHAR(50),
            preferred_language VARCHAR(10) DEFAULT 'en',
            total_xp INTEGER DEFAULT 0,
            streak_days INTEGER DEFAULT 0,
            longest_streak INTEGER DEFAULT 0,
            preferences JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_activity_at TIMESTAMP
        )
    """)
    print("  ✓ learners table")

    # Create courses table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id VARCHAR(36) PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            description TEXT NOT NULL,
            thumbnail_url VARCHAR(500),
            difficulty VARCHAR(20) DEFAULT 'beginner',
            estimated_hours INTEGER DEFAULT 0,
            tags JSONB DEFAULT '[]',
            is_published BOOLEAN DEFAULT FALSE,
            author VARCHAR(100) DEFAULT 'Course Companion Team',
            version VARCHAR(20) DEFAULT '1.0.0',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ courses table")

    # Create modules table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS modules (
            id VARCHAR(36) PRIMARY KEY,
            course_id VARCHAR(36) NOT NULL REFERENCES courses(id),
            title VARCHAR(200) NOT NULL,
            description TEXT,
            order_index INTEGER DEFAULT 0,
            estimated_minutes INTEGER DEFAULT 60,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ modules table")

    # Create topics table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS topics (
            id VARCHAR(36) PRIMARY KEY,
            module_id VARCHAR(36) NOT NULL REFERENCES modules(id),
            title VARCHAR(200) NOT NULL,
            content TEXT NOT NULL,
            content_type VARCHAR(20) DEFAULT 'text',
            order_index INTEGER DEFAULT 0,
            estimated_minutes INTEGER DEFAULT 15,
            learning_objectives JSONB DEFAULT '[]',
            keywords JSONB DEFAULT '[]',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ topics table")

    # Create learner_courses table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS learner_courses (
            id VARCHAR(36) PRIMARY KEY,
            learner_id VARCHAR(36) NOT NULL REFERENCES learners(id),
            course_id VARCHAR(36) NOT NULL REFERENCES courses(id),
            completion_percentage INTEGER DEFAULT 0,
            current_module_id VARCHAR(36),
            current_topic_id VARCHAR(36),
            enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_accessed_at TIMESTAMP,
            UNIQUE(learner_id, course_id)
        )
    """)
    print("  ✓ learner_courses table")

    # Create learner_progress table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS learner_progress (
            id VARCHAR(36) PRIMARY KEY,
            learner_id VARCHAR(36) NOT NULL REFERENCES learners(id),
            course_id VARCHAR(36) NOT NULL,
            lesson_id VARCHAR(36),
            quiz_id VARCHAR(36),
            time_spent_seconds INTEGER,
            score INTEGER,
            xp_earned INTEGER DEFAULT 0,
            notes TEXT,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ learner_progress table")

    # Create quizzes table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS quizzes (
            id VARCHAR(36) PRIMARY KEY,
            course_id VARCHAR(36) NOT NULL,
            topic_id VARCHAR(36) NOT NULL REFERENCES topics(id),
            title VARCHAR(200) NOT NULL,
            description TEXT,
            difficulty VARCHAR(20) DEFAULT 'adaptive',
            time_limit_minutes INTEGER,
            passing_score INTEGER DEFAULT 70,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ quizzes table")

    # Create questions table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id VARCHAR(36) PRIMARY KEY,
            quiz_id VARCHAR(36) NOT NULL REFERENCES quizzes(id),
            question_type VARCHAR(30) NOT NULL,
            question_text TEXT NOT NULL,
            options JSONB,
            correct_answer VARCHAR(500) NOT NULL,
            explanation TEXT,
            points INTEGER DEFAULT 10,
            hint TEXT,
            order_index INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ questions table")

    # Create quiz_answers table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS quiz_answers (
            id VARCHAR(36) PRIMARY KEY,
            learner_id VARCHAR(36) NOT NULL,
            quiz_id VARCHAR(36) NOT NULL,
            question_id VARCHAR(36) NOT NULL,
            answer VARCHAR(500) NOT NULL,
            is_correct BOOLEAN DEFAULT FALSE,
            points_earned INTEGER DEFAULT 0,
            answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ quiz_answers table")

    # Create achievement_definitions table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS achievement_definitions (
            id VARCHAR(36) PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            description TEXT NOT NULL,
            icon_url VARCHAR(500) NOT NULL,
            category VARCHAR(50) NOT NULL,
            tier VARCHAR(20) NOT NULL,
            points INTEGER DEFAULT 0,
            criteria JSONB
        )
    """)
    print("  ✓ achievement_definitions table")

    # Create learner_achievements table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS learner_achievements (
            id VARCHAR(36) PRIMARY KEY,
            learner_id VARCHAR(36) NOT NULL REFERENCES learners(id),
            achievement_id VARCHAR(36) NOT NULL,
            course_id VARCHAR(36),
            earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ learner_achievements table")

    # Create learner_preferences table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS learner_preferences (
            id VARCHAR(36) PRIMARY KEY,
            learner_id VARCHAR(36) UNIQUE NOT NULL REFERENCES learners(id),
            daily_goal_minutes INTEGER DEFAULT 30,
            email_notifications BOOLEAN DEFAULT TRUE,
            push_notifications BOOLEAN DEFAULT TRUE,
            weekly_progress_reports BOOLEAN DEFAULT TRUE,
            difficulty_preference VARCHAR(20) DEFAULT 'balanced',
            show_in_leaderboard BOOLEAN DEFAULT TRUE,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ learner_preferences table")

    # Create search_history table
    await database.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            id VARCHAR(36) PRIMARY KEY,
            learner_id VARCHAR(36) NOT NULL,
            query VARCHAR(500) NOT NULL,
            result_count INTEGER DEFAULT 0,
            searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("  ✓ search_history table")

    # Create indexes
    print("\nCreating indexes...")
    await database.execute("CREATE INDEX IF NOT EXISTS idx_modules_course ON modules(course_id)")
    await database.execute("CREATE INDEX IF NOT EXISTS idx_topics_module ON topics(module_id)")
    await database.execute("CREATE INDEX IF NOT EXISTS idx_progress_learner ON learner_progress(learner_id)")
    await database.execute("CREATE INDEX IF NOT EXISTS idx_progress_course ON learner_progress(course_id)")
    await database.execute("CREATE INDEX IF NOT EXISTS idx_quiz_topic ON quizzes(topic_id)")
    await database.execute("CREATE INDEX IF NOT EXISTS idx_search_history_learner ON search_history(learner_id)")
    print("  ✓ Indexes created")


async def seed_data():
    """Seed initial data."""
    print("\nSeeding initial data...")

    # Create sample achievement definitions
    achievements = [
        ("first-lesson", "First Steps", "Completed your first lesson", "🏅", "progress", "bronze", 10, {"type": "lessons", "target": 1}),
        ("week-streak", "Week Warrior", "Learned for 7 consecutive days", "🔥", "progress", "silver", 50, {"type": "streak", "target": 7}),
        ("month-streak", "Monthly Master", "Learned for 30 consecutive days", "⚡", "progress", "gold", 200, {"type": "streak", "target": 30}),
        ("quiz-ace", "Quiz Ace", "Got 100% on a quiz", "🎯", "mastery", "bronze", 25, {"type": "perfect_quiz", "target": 1}),
        ("explorer", "Course Explorer", "Explored 5 different courses", "🗺️", "progress", "silver", 75, {"type": "courses", "target": 5}),
        ("dedication", "Dedicated Learner", "Earned 1000 XP", "⭐", "mastery", "gold", 150, {"type": "xp", "target": 1000}),
    ]

    for ach_id, name, desc, icon, category, tier, points, criteria in achievements:
        try:
            await database.execute("""
                INSERT INTO achievement_definitions (id, name, description, icon_url, category, tier, points, criteria)
                VALUES (:id, :name, :description, :icon, :category, :tier, :points, :criteria)
                ON CONFLICT (id) DO NOTHING
            """, {
                "id": ach_id,
                "name": name,
                "description": desc,
                "icon": icon,
                "category": category,
                "tier": tier,
                "points": points,
                "criteria": criteria,
            })
        except Exception:
            pass

    print("  ✓ Achievement definitions seeded")
    print("\nDatabase initialization complete!")


async def main():
    """Main function."""
    print("Initializing Course Companion database...\n")

    try:
        await database.connect()
        await create_tables()
        await seed_data()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await database.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
