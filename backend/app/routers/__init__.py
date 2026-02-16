"""
Initialize routers package.
"""
from app.routers.auth import router as auth_router
from app.routers.chat import router as chat_router
from app.routers.ai import router as ai_router
from app.routers.history import router as history_router

__all__ = ["auth_router", "chat_router", "ai_router", "history_router"]
