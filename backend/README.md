# 🚀 Project Flow Backend

A comprehensive, production-ready backend for project management with AI integration. Built with FastAPI, PostgreSQL, and Groq AI.

## 📋 Features

✅ **Complete API** - RESTful API with 30+ endpoints  
✅ **Authentication** - JWT-based authentication  
✅ **Real-time Updates** - WebSocket support for live notifications  
✅ **AI Integration** - Groq Llama 3 for automatic task generation  
✅ **Database** - PostgreSQL with 13 optimized tables  
✅ **Docker Ready** - Docker & Docker Compose setup included  
✅ **Security** - JWT, CORS, input validation  
✅ **Scalable** - Service-based architecture  

## 🏗️ Architecture

```
backend/
├── app/
│   ├── config/          # Configuration & database setup
│   ├── models/          # SQLAlchemy database models
│   ├── schemas/         # Pydantic request/response schemas
│   ├── routes/          # API endpoints
│   ├── services/        # Business logic
│   ├── utils/           # Utilities (auth, AI, file handling)
│   ├── websocket/       # WebSocket handlers
│   └── database/        # Database connection
├── main.py              # FastAPI app entry point
├── requirements.txt     # Python dependencies
├── Dockerfile           # Docker configuration
├── docker-compose.yml   # Docker Compose setup
└── .env.example         # Environment variables template
```

## 📊 Database Schema

### 13 Tables:

| Table | Purpose |
|-------|---------|
| `users` | User accounts & profiles |
| `projects` | Project management |
| `tasks` | Tasks & subtasks |
| `labels` | Task/project labels |
| `templates` | Reusable task templates |
| `template_tasks` | Tasks in templates |
| `permissions` | User permissions |
| `activities` | Activity logs |
| `notifications` | User notifications |
| `user_task_mapping` | Task assignments |
| `label_task_mapping` | Task labels |
| `label_project_mapping` | Project labels |
| `project_user_mapping` | Team members |

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Groq API Key (free at https://console.groq.com)

### 2. Setup Environment

```bash
# Clone/navigate to backend folder
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env
```

### 3. Configure .env
Edit `.env` with your settings:
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/project_flow_db
SECRET_KEY=your-secret-key-min-32-chars-change-in-production
GROQ_API_KEY=your-groq-api-key-from-console
DEBUG=True
```

### 4. Setup Database

**Option A: Docker (Recommended)**
```bash
docker-compose up -d postgres pgadmin
```
Access pgAdmin: http://localhost:5050 (admin@example.com / admin)

**Option B: Manual PostgreSQL**
```sql
CREATE DATABASE project_flow_db;
```

### 5. Run Backend

**Local Development:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**With Docker Compose:**
```bash
docker-compose up
```

### 6. Access API
- **API Base**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📚 API Reference

### Authentication Endpoints
```
POST   /api/auth/register       - Register new user
POST   /api/auth/login          - Login and get JWT token
POST   /api/auth/refresh        - Refresh access token
```

### User Endpoints
```
GET    /api/users/me            - Get current user profile
GET    /api/users/{user_id}     - Get user by ID
GET    /api/users/              - List all users
PUT    /api/users/{user_id}     - Update user profile
```

### Project Endpoints
```
POST   /api/projects/                            - Create project
GET    /api/projects/                            - List projects
GET    /api/projects/{project_id}                - Get project details
PUT    /api/projects/{project_id}                - Update project
DELETE /api/projects/{project_id}                - Delete project
POST   /api/projects/{project_id}/members/{uid}  - Add team member
DELETE /api/projects/{project_id}/members/{uid}  - Remove team member
```

### Task Endpoints
```
POST   /api/tasks/                      - Create task
GET    /api/tasks/{task_id}             - Get task details
GET    /api/tasks/project/{project_id}  - Get all project tasks
GET    /api/tasks/user/my-tasks         - Get assigned tasks
PUT    /api/tasks/{task_id}             - Update task
DELETE /api/tasks/{task_id}             - Delete task (soft)
```

### AI Endpoints
```
POST   /api/ai/generate-tasks   - Generate tasks using Groq Llama 3
```

### WebSocket
```
WS     /ws/{user_id}            - Real-time notifications
```

## 🔐 Authentication

All protected endpoints require JWT Bearer token:

```bash
curl -H "Authorization: Bearer <your-token>" \
     http://localhost:8000/api/users/me
```

Get token via login:
```bash
curl -X POST http://localhost:8000/api/auth/login \
     -H "Content-Type: application/json" \
     -d '{"email": "user@example.com", "password": "password"}'
```

## 🤖 AI Task Generation

Generate tasks automatically using Groq Llama 3:

```bash
curl -X POST http://localhost:8000/api/ai/generate-tasks \
     -H "Authorization: Bearer <token>" \
     -H "Content-Type: application/json" \
     -d '{
       "project_id": "project-123",
       "prompt": "Create a mobile app with user authentication and dashboard",
       "number_of_tasks": 5,
       "suggested_role": "developer"
     }'
```

## 🔄 WebSocket Real-time Updates

Connect to WebSocket for live notifications:

```javascript
// JavaScript example
const ws = new WebSocket('ws://localhost:8000/ws/user-id-here');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log('Notification:', message);
};

ws.send(JSON.stringify({
  type: 'task_update',
  data: { task_id: '123', status: 'in-progress' }
}));
```

## 📋 Example API Calls

### Register User
```bash
POST /api/auth/register
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword123",
  "app_role": "manager"
}
```

### Create Project
```bash
POST /api/projects/
Authorization: Bearer <token>

{
  "name": "Mobile App Development",
  "description": "Build a React Native mobile app",
  "status": "active",
  "start_date": "2024-01-15T00:00:00",
  "end_date": "2024-03-15T00:00:00",
  "team_member_ids": ["user-2", "user-3"]
}
```

### Create Task
```bash
POST /api/tasks/
Authorization: Bearer <token>

{
  "name": "Setup Authentication",
  "description": "Implement JWT authentication",
  "project_id": "project-123",
  "priority": "high",
  "estimated_time": "3 days",
  "assignee_ids": ["user-2"],
  "label_ids": ["label-1"]
}
```

### Update Task Status
```bash
PUT /api/tasks/task-123
Authorization: Bearer <token>

{
  "status": "in-progress"
}
```

## 🧪 Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app
```

## 🐳 Docker Deployment

### Build Docker Image
```bash
docker build -t project-flow-backend .
```

### Run with Docker Compose
```bash
docker-compose up -d
```

### View Logs
```bash
docker-compose logs -f backend
```

### Stop Services
```bash
docker-compose down
```

## 🔒 Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| DATABASE_URL | ✅ | - | PostgreSQL connection string |
| SECRET_KEY | ✅ | - | JWT secret key (min 32 chars) |
| GROQ_API_KEY | ✅ | - | Groq API key for AI |
| DEBUG | ❌ | False | Debug mode |
| ENVIRONMENT | ❌ | development | Environment (development/production) |
| ACCESS_TOKEN_EXPIRE_MINUTES | ❌ | 30 | JWT expiration time |
| ORIGINS | ❌ | localhost | CORS allowed origins |
| LOG_LEVEL | ❌ | INFO | Logging level |

## 📈 Performance Considerations

- ✅ Database indexes on frequently queried columns
- ✅ Connection pooling configured
- ✅ Virtual tables for common queries
- ✅ Soft delete for tasks (no permanent data loss)
- ✅ Pagination support on list endpoints

## 🔒 Security Features

- ✅ JWT token-based authentication
- ✅ Password hashing with bcrypt
- ✅ CORS middleware configured
- ✅ Input validation using Pydantic
- ✅ SQL injection protection via ORM
- ✅ Trusted host middleware
- ✅ Environment variables for sensitive data

## 🚨 Error Handling

API returns standard HTTP status codes:
- `200` - Success
- `201` - Created
- `400` - Bad request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not found
- `500` - Server error

Error response format:
```json
{
  "detail": "Error message describing what went wrong"
}
```

## 📦 Production Checklist

- [ ] Change `SECRET_KEY` to strong random string
- [ ] Set `DEBUG=False`
- [ ] Update `ENVIRONMENT=production`
- [ ] Use strong database password
- [ ] Enable HTTPS
- [ ] Setup logging and monitoring
- [ ] Configure backup strategy
- [ ] Setup CI/CD pipeline
- [ ] Add rate limiting
- [ ] Enable request logging

## 🐛 Troubleshooting

### Database Connection Error
```
Check if postgres is running:
docker-compose ps
```

### AI Tasks Not Generating
```
Verify GROQ_API_KEY is set in .env
Test API key: https://console.groq.com
```

### WebSocket Connection Issues
```
Check frontend CORS is configured correctly
Verify WS protocol is working: ws:// not http://
```

### Port Already in Use
```bash
# Change port in docker-compose.yml or uvicorn command
uvicorn main:app --port 8001
```

## 📚 Documentation

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Groq API Documentation](https://console.groq.com/docs)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [WebSockets](https://websockets.readthedocs.io/)

## 📞 Support & Contributing

Found an issue? Have suggestions? 

1. Check existing issues
2. Create detailed bug report
3. Submit pull request with fixes

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

---

**Happy Coding! 🎉**

Built with ❤️ for efficient project management
