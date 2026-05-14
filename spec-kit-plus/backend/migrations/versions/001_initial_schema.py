"""Initial schema

Revision ID: 001
Revises:
Create Date: 2026-01-15
"""
from alembic import op
import sqlalchemy as sa


def upgrade():
    op.create_table(
        'learners',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('password_hash', sa.String(255)),
        sa.Column('bio', sa.Text),
        sa.Column('avatar_url', sa.String(500)),
        sa.Column('timezone', sa.String(50)),
        sa.Column('preferred_language', sa.String(10), server_default='en'),
        sa.Column('total_xp', sa.Integer, server_default='0'),
        sa.Column('streak_days', sa.Integer, server_default='0'),
        sa.Column('longest_streak', sa.Integer, server_default='0'),
        sa.Column('preferences', sa.JSON),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('last_activity_at', sa.DateTime(timezone=True)),
    )

    op.create_table(
        'courses',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text, nullable=False),
        sa.Column('short_description', sa.String(500)),
        sa.Column('thumbnail_url', sa.String(500)),
        sa.Column('preview_video_url', sa.String(500)),
        sa.Column('difficulty', sa.String(20), server_default='beginner'),
        sa.Column('estimated_hours', sa.Integer, server_default='0'),
        sa.Column('tags', sa.JSON),
        sa.Column('is_published', sa.Boolean, server_default='false'),
        sa.Column('is_featured', sa.Boolean, server_default='false'),
        sa.Column('language', sa.String(20), server_default='en'),
        sa.Column('price', sa.Float, server_default='0'),
        sa.Column('currency', sa.String(10), server_default='USD'),
        sa.Column('average_rating', sa.Float),
        sa.Column('review_count', sa.Integer, server_default='0'),
        sa.Column('enrollment_count', sa.Integer, server_default='0'),
        sa.Column('author', sa.String(100), server_default='Course Companion Team'),
        sa.Column('version', sa.String(20), server_default='1.0.0'),
        sa.Column('category_id', sa.String(36)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'modules',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('course_id', sa.String(36), sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text),
        sa.Column('order_index', sa.Integer, server_default='0'),
        sa.Column('estimated_minutes', sa.Integer, server_default='60'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'topics',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('module_id', sa.String(36), sa.ForeignKey('modules.id'), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('content_type', sa.String(20), server_default='text'),
        sa.Column('order_index', sa.Integer, server_default='0'),
        sa.Column('estimated_minutes', sa.Integer, server_default='15'),
        sa.Column('learning_objectives', sa.JSON),
        sa.Column('keywords', sa.JSON),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'quizzes',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('course_id', sa.String(36), nullable=False),
        sa.Column('topic_id', sa.String(36), sa.ForeignKey('topics.id'), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text),
        sa.Column('difficulty', sa.String(20), server_default='adaptive'),
        sa.Column('time_limit_minutes', sa.Integer),
        sa.Column('passing_score', sa.Integer, server_default='70'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'questions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('quiz_id', sa.String(36), sa.ForeignKey('quizzes.id'), nullable=False),
        sa.Column('question_type', sa.String(30), nullable=False),
        sa.Column('question_text', sa.Text, nullable=False),
        sa.Column('options', sa.JSON),
        sa.Column('correct_answer', sa.String(500), nullable=False),
        sa.Column('explanation', sa.Text),
        sa.Column('points', sa.Integer, server_default='10'),
        sa.Column('hint', sa.Text),
        sa.Column('order_index', sa.Integer, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'learner_courses',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('learner_id', sa.String(36), sa.ForeignKey('learners.id'), nullable=False),
        sa.Column('course_id', sa.String(36), sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('completion_percentage', sa.Integer, server_default='0'),
        sa.Column('current_module_id', sa.String(36)),
        sa.Column('current_topic_id', sa.String(36)),
        sa.Column('enrolled_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('last_accessed_at', sa.DateTime(timezone=True)),
    )

    op.create_table(
        'learner_progress',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('learner_id', sa.String(36), sa.ForeignKey('learners.id'), nullable=False),
        sa.Column('course_id', sa.String(36), nullable=False),
        sa.Column('lesson_id', sa.String(36)),
        sa.Column('quiz_id', sa.String(36)),
        sa.Column('time_spent_seconds', sa.Integer),
        sa.Column('score', sa.Integer),
        sa.Column('xp_earned', sa.Integer, server_default='0'),
        sa.Column('notes', sa.Text),
        sa.Column('completed_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'quiz_answers',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('learner_id', sa.String(36), nullable=False),
        sa.Column('quiz_id', sa.String(36), nullable=False),
        sa.Column('question_id', sa.String(36), nullable=False),
        sa.Column('attempt_id', sa.String(36)),
        sa.Column('answer', sa.String(500)),
        sa.Column('selected_option_ids', sa.JSON),
        sa.Column('text_answer', sa.Text),
        sa.Column('is_correct', sa.Boolean, server_default='false'),
        sa.Column('points_earned', sa.Integer, server_default='0'),
        sa.Column('answered_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'achievement_definitions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text, nullable=False),
        sa.Column('icon_url', sa.String(500), nullable=False),
        sa.Column('category', sa.String(50), nullable=False),
        sa.Column('tier', sa.String(20), nullable=False),
        sa.Column('points', sa.Integer, server_default='0'),
        sa.Column('criteria', sa.JSON),
    )

    op.create_table(
        'learner_achievements',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('learner_id', sa.String(36), sa.ForeignKey('learners.id'), nullable=False),
        sa.Column('achievement_id', sa.String(36), nullable=False),
        sa.Column('course_id', sa.String(36)),
        sa.Column('earned_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'learner_preferences',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('learner_id', sa.String(36), sa.ForeignKey('learners.id'), unique=True, nullable=False),
        sa.Column('daily_goal_minutes', sa.Integer, server_default='30'),
        sa.Column('email_notifications', sa.Boolean, server_default='true'),
        sa.Column('push_notifications', sa.Boolean, server_default='true'),
        sa.Column('weekly_progress_reports', sa.Boolean, server_default='true'),
        sa.Column('difficulty_preference', sa.String(20), server_default='balanced'),
        sa.Column('show_in_leaderboard', sa.Boolean, server_default='true'),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'search_history',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('learner_id', sa.String(36), nullable=False),
        sa.Column('query', sa.String(500), nullable=False),
        sa.Column('result_count', sa.Integer, server_default='0'),
        sa.Column('searched_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'quiz_options',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('question_id', sa.String(36), sa.ForeignKey('questions.id'), nullable=False),
        sa.Column('option_text', sa.Text, nullable=False),
        sa.Column('option_letter', sa.String(1)),
        sa.Column('is_correct', sa.Boolean, server_default='false'),
        sa.Column('order_index', sa.Integer, server_default='0'),
    )

    op.create_table(
        'quiz_attempts',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('learner_id', sa.String(36), sa.ForeignKey('learners.id'), nullable=False),
        sa.Column('quiz_id', sa.String(36), sa.ForeignKey('quizzes.id'), nullable=False),
        sa.Column('score_percentage', sa.Integer),
        sa.Column('total_correct', sa.Integer, server_default='0'),
        sa.Column('total_questions', sa.Integer, server_default='0'),
        sa.Column('status', sa.String(20), server_default='in_progress'),
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(timezone=True)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade():
    op.drop_table('quiz_attempts')
    op.drop_table('quiz_options')
    op.drop_table('search_history')
    op.drop_table('learner_preferences')
    op.drop_table('learner_achievements')
    op.drop_table('achievement_definitions')
    op.drop_table('quiz_answers')
    op.drop_table('learner_progress')
    op.drop_table('learner_courses')
    op.drop_table('questions')
    op.drop_table('quizzes')
    op.drop_table('topics')
    op.drop_table('modules')
    op.drop_table('courses')
    op.drop_table('learners')


def upgrade_v2():
    """Add new fields to courses table (post-initial migration)."""
    op.add_column('courses', sa.Column('short_description', sa.String(500), nullable=True))
    op.add_column('courses', sa.Column('preview_video_url', sa.String(500), nullable=True))
    op.add_column('courses', sa.Column('price', sa.Float, server_default='0'))
    op.add_column('courses', sa.Column('currency', sa.String(10), server_default='USD'))
    op.add_column('courses', sa.Column('average_rating', sa.Float, nullable=True))
    op.add_column('courses', sa.Column('review_count', sa.Integer, server_default='0'))
    op.add_column('courses', sa.Column('enrollment_count', sa.Integer, server_default='0'))
    op.add_column('courses', sa.Column('is_featured', sa.Boolean, server_default='false'))
    op.add_column('courses', sa.Column('language', sa.String(20), server_default='en'))
    op.add_column('courses', sa.Column('category_id', sa.String(36), nullable=True))


if __name__ == "__opspace__":
    upgrade_v2()
