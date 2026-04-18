from app.routes.auth_routes import router as auth_router
from app.routes.user_routes import router as user_router
from app.routes.project_routes import router as project_router
from app.routes.task_routes import router as task_router
from app.routes.ai_routes import router as ai_router
from app.routes.label_routes import router as label_router
from app.routes.template_routes import router as template_router
from app.routes.permission_routes import router as permission_router

__all__ = [
    "auth_router",
    "user_router",
    "project_router",
    "task_router",
    "ai_router",
    "label_router",
    "template_router",
    "permission_router"
]
