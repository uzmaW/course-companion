"""
API Routes initialization.

This module aggregates all API routes and provides a single router
for inclusion in the main FastAPI application.
"""

from fastapi import APIRouter

from src.api.routes.courses import router as courses_router
from src.api.routes.learners import router as learners_router
from src.api.routes.progress import router as progress_router
from src.api.routes.quizzes import router as quizzes_router
from src.api.routes.achievements import router as achievements_router
from src.api.routes.search import router as search_router
from src.api.routes.auth import router as auth_router
from src.api.routes.access import router as access_router
from src.api.routes.modules import router as modules_router

router = APIRouter()

# Include all route modules
router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
router.include_router(courses_router, prefix="/courses", tags=["Courses"])
router.include_router(learners_router, prefix="/learners", tags=["Learners"])
router.include_router(progress_router, prefix="/progress", tags=["Progress"])
router.include_router(quizzes_router, prefix="/quizzes", tags=["Quizzes"])
router.include_router(achievements_router, prefix="/achievements", tags=["Achievements"])
router.include_router(search_router, prefix="/search", tags=["Search"])
router.include_router(access_router, prefix="/access", tags=["Access Control"])
router.include_router(modules_router, prefix="/modules", tags=["Modules"])
