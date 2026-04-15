# Project Flow Backend - Setup Guide

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose (optional)
- Groq API Key (from https://console.groq.com)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update:

```bash
cp .env.example .env
```

Edit `.env` with your settings:
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/project_flow_db
SECRET_KEY=your-secret-key-min-32-chars
GROQ_API_KEY=your-groq-api-key
DEBUG=True
ENVIRONMENT=development
```

### 3. Setup PostgreSQL Database

#### Option A: Using Docker Compose
```bash
docker-compose up -d postgres pgadmin
```

Access pgAdmin: http://localhost:5050
- Email: admin@example.com
- Password: admin

#### Option B: Manual PostgreSQL Installation
1. Install PostgreSQL
2. Create database:
```sql
CREATE DATABASE project_flow_db;
```

### 4. Run the Application

#### Option A: Local Development
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Option B: Using Docker Compose
```bash
docker-compose up
```

### 5. Access the API

- API: http://localhost:8000
- Docs (Swagger): http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## 📊 Database Schema

### Tables Created:

1. **users** - User accounts and authentication
2. **projects** - Projects management
3. **tasks** - Tasks and sub-tasks
4. **labels** - Task and project labels
5. **templates** - Reusable task templates
6. **template_tasks** - Tasks within templates
7. **permissions** - User permissions
8. **activities** - Activity log
9. **notifications** - User notifications
10. **user_task_mapping** - Task assignments
11. **label_task_mapping** - Task labels
12. **label_project_mapping** - Project labels
13. **project_user_mapping** - Project team members

---

## 🔑 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get token
- `POST /api/auth/refresh` - Refresh token

### Users
- `GET /api/users/me` - Get current user
- `GET /api/users/{user_id}` - Get user by ID
- `GET /api/users/` - List all users
- `PUT /api/users/{user_id}` - Update user

### Projects
- `POST /api/projects/` - Create project
- `GET /api/projects/` - List projects
- `GET /api/projects/{project_id}` - Get project details
- `PUT /api/projects/{project_id}` - Update project
- `DELETE /api/projects/{project_id}` - Delete project
- `POST /api/projects/{project_id}/members/{user_id}` - Add team member
- `DELETE /api/projects/{project_id}/members/{user_id}` - Remove team member

### Tasks
- `POST /api/tasks/` - Create task
- `GET /api/tasks/{task_id}` - Get task
- `GET /api/tasks/project/{project_id}` - Get project tasks
- `GET /api/tasks/user/my-tasks` - Get my tasks
- `PUT /api/tasks/{task_id}` - Update task
- `DELETE /api/tasks/{task_id}` - Delete task

### AI
- `POST /api/ai/generate-tasks` - Generate tasks with AI

### WebSocket
- `WS /ws/{user_id}` - Real-time notifications

---

## 🧪 Testing

```bash
# Run tests (when test setup is ready)
pytest
```

---

## 📝 Environment Variables Reference

| Variable | Required | Default | Example |
|----------|----------|---------|---------|
| DATABASE_URL | Yes | - | postgresql://postgres:password@localhost:5432/project_flow_db |
| SECRET_KEY | Yes | - | your-secret-key-min-32-chars |
| ALGORITHM | No | HS256 | HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | No | 30 | 30 |
| GROQ_API_KEY | Yes* | - | groq_api_key_here |
| GROQ_MODEL | No | llama-3.1-70b-versatile | llama-3.1-70b-versatile |
| DEBUG | No | False | True |
| ENVIRONMENT | No | development | development/production |
| ORIGINS | No | localhost:5173 | http://localhost:5173,http://localhost:3000 |

*Required if using AI task generation feature

---

## 🔐 Security Tips

1. Change `SECRET_KEY` in production
2. Use strong database password
3. Enable HTTPS in production
4. Keep Groq API key secure
5. Use environment variables for sensitive data
6. Implement rate limiting
7. Add request validation

---

## 📚 Additional Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [Groq API Docs](https://console.groq.com/docs)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)

---

## 🐛 Troubleshooting

### Database Connection Error
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Ensure database exists

### AI Tasks Not Generating
- Check GROQ_API_KEY is set
- Verify Groq API is accessible
- Check API key is valid in console.groq.com

### WebSocket Connection Issues
- Ensure frontend CORS is configured correctly
- Check WebSocket URL format
- Verify firewall allows WebSocket connections

---

## 📞 Support

For issues, create a GitHub issue or contact the development team.
