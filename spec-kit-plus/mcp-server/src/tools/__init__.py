"""
MCP Server tools for Course Companion.

This module exports all available tool handlers for the MCP server.
Each tool handler implements a specific capability of the Course Companion platform.
"""

from mcp_server.tools.base import ToolHandler
from mcp_server.tools.course_content import (
    GetCourseContentHandler,
    SearchCourseContentHandler,
    GetLearnerPathHandler,
)
from mcp_server.tools.progress import (
    GetLearnerProgressHandler,
    RecordLessonCompleteHandler,
    GetLeaderboardHandler,
)
from mcp_server.tools.quiz import (
    GenerateQuizHandler,
    SubmitQuizAnswerHandler,
    GetQuizResultsHandler,
)
from mcp_server.tools.learning_support import (
    ExplainConceptHandler,
    SocraticGuidanceHandler,
    GetAchievementsHandler,
)

__all__ = [
    "ToolHandler",
    # Course Content Tools
    "GetCourseContentHandler",
    "SearchCourseContentHandler",
    "GetLearnerPathHandler",
    # Progress Tracking Tools
    "GetLearnerProgressHandler",
    "RecordLessonCompleteHandler",
    "GetLeaderboardHandler",
    # Quiz and Assessment Tools
    "GenerateQuizHandler",
    "SubmitQuizAnswerHandler",
    "GetQuizResultsHandler",
    # Learning Support Tools
    "ExplainConceptHandler",
    "SocraticGuidanceHandler",
    "GetAchievementsHandler",
]


def get_all_handlers() -> list[ToolHandler]:
    """Return all tool handlers for registration."""
    return [
        # Course Content Tools
        GetCourseContentHandler(),
        SearchCourseContentHandler(),
        GetLearnerPathHandler(),
        # Progress Tracking Tools
        GetLearnerProgressHandler(),
        RecordLessonCompleteHandler(),
        GetLeaderboardHandler(),
        # Quiz and Assessment Tools
        GenerateQuizHandler(),
        SubmitQuizAnswerHandler(),
        GetQuizResultsHandler(),
        # Learning Support Tools
        ExplainConceptHandler(),
        SocraticGuidanceHandler(),
        GetAchievementsHandler(),
    ]
