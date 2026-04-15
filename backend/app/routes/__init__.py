from app.routes.auth_routes import router as auth_router
from app.routes.user_routes import router as user_router
from app.routes.project_routes import router as project_router
from app.routes.task_routes import router as task_router
from app.routes.ai_routes import router as ai_router

__all__ = ["auth_router", "user_router", "project_router", "task_router", "ai_router"]
