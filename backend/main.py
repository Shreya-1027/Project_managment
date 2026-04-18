from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi import HTTPException

# ── Database Setup ────────────────────────────────────────────────────────────
from app.database import engine, Base
from app.models.models import User, Project, Task, Label, Template, Permission, Activity, Notification, UserTaskMapping, LabelTaskMapping, LabelProjectMapping, ProjectUserMapping, TemplateTask

# Create all tables on startup
Base.metadata.create_all(bind=engine)

# ── Routers ───────────────────────────────────────────────────────────────────
from app.routes.auth_routes import router as auth_router
from app.routes.user_routes import router as user_router
from app.routes.project_routes import router as project_router
from app.routes.task_routes import router as task_router
from app.routes.label_routes import router as label_router
from app.routes.template_routes import router as template_router
from app.routes.permission_routes import router as permission_router
from app.routes.ai_routes import router as ai_router

app = FastAPI(title="Project Management API", version="1.0.0")

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",
        "http://localhost:8081",
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:8080",
        "http://127.0.0.1:8081",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        # Add production URL here e.g. "https://your-app.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Global Exception Handlers ─────────────────────────────────────────────────
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers={"Access-Control-Allow-Origin": "*"}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    print(f"[Global Exception Handler] {type(exc).__name__}: {str(exc)}")
    import traceback
    print(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"},
        headers={"Access-Control-Allow-Origin": "*"}
    )

# ── Register routers ──────────────────────────────────────────────────────────
app.include_router(auth_router)                                          # /api/auth/*
app.include_router(user_router)                                          # /api/users/*
app.include_router(project_router)                                       # /api/projects/*
app.include_router(task_router)                                          # /api/tasks/*
app.include_router(label_router)                                         # /api/labels/*
app.include_router(template_router)                                      # /api/templates/*
app.include_router(permission_router)                                    # /api/permissions/*
app.include_router(ai_router)                                            # /api/ai/*


@app.get("/health")
def health_check():
    return {"status": "ok"}