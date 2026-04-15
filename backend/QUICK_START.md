# ✅ Project Flow Backend - Quick Start Checklist

## 🎯 Getting Started in 5 Minutes

### Step 1: Prerequisites (2 min)
- [ ] Install Python 3.11+ from python.org
- [ ] Install Docker (optional but recommended)
- [ ] Get Groq API key from https://console.groq.com (free, takes 1 min)

### Step 2: Environment Setup (2 min)
```bash
cd backend
python -m venv venv
source venv/bin/activate           # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### Step 3: Configure .env (1 min)
Edit `backend/.env`:
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/project_flow_db
SECRET_KEY=your-secret-key-min-32-chars-change-in-prod
GROQ_API_KEY=paste-your-groq-api-key-here
DEBUG=True
```

### Step 4: Database (1 min)
**Option A - Docker (Easiest):**
```bash
docker-compose up -d postgres
```

**Option B - Manual PostgreSQL:**
```bash
createdb project_flow_db  # or use pgAdmin
```

### Step 5: Run API (1 min)
```bash
uvicorn main:app --reload
```

Then open: **http://localhost:8000/docs** ✨

---

## 🧪 First API Tests

### Test 1: Register User
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "password123"
  }'
```

### Test 2: Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123"
  }'
```
✅ Save the `access_token` from response!

### Test 3: Get Current User
```bash
curl http://localhost:8000/api/users/me \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Test 4: Create Project
```bash
curl -X POST http://localhost:8000/api/projects/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My First Project",
    "description": "A test project"
  }'
```

### Test 5: Get Projects
```bash
curl http://localhost:8000/api/projects/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 📂 Key Files to Know

| File | Purpose | Edit? |
|------|---------|-------|
| `.env` | Configuration | ✏️ YES - Required |
| `main.py` | FastAPI app | ❌ Optional |
| `requirements.txt` | Dependencies | ❌ No |
| `app/models/models.py` | Database tables | ❌ No |
| `app/routes/` | API endpoints | ✏️ Maybe - to add more |
| `docker-compose.yml` | Docker setup | ✏️ Optional tweaks |

---

## 🚀 Full Setup with Docker (Easiest)

```bash
# 1. Configure .env
cp .env.example .env
# Edit .env with your settings

# 2. Start all services
docker-compose up

# 3. That's it! Services running:
# - Backend: http://localhost:8000
# - pgAdmin: http://localhost:5050 (admin@example.com / admin)
# - PostgreSQL: localhost:5432

# Check logs
docker-compose logs -f backend
```

---

## 🔧 Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'fastapi'`
```bash
pip install -r requirements.txt
```

### Issue: Database connection error
```bash
# Check if postgres is running
docker-compose ps

# Or start it
docker-compose up -d postgres
```

### Issue: `Port 8000 already in use`
```bash
uvicorn main:app --port 8001
```

### Issue: AI tasks not generating
- Check GROQ_API_KEY in .env
- Verify key at https://console.groq.com

### Issue: pgAdmin won't connect
- Wait 30 seconds for postgres to start
- Check docker-compose logs

---

## 📊 Database Access

### Via PgAdmin (GUI - Recommended)
1. Open http://localhost:5050
2. Email: admin@example.com
3. Password: admin
4. Connect to postgres server

### Via Command Line
```bash
psql -U postgres -d project_flow_db

# Useful commands:
\dt              # List tables
\d users         # Describe table
SELECT * FROM users;
q                # Quit
```

---

## 🎯 Common Tasks

### Add More Project Members
```bash
curl -X POST http://localhost:8000/api/projects/{project_id}/members/{user_id} \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Assign Task to User
```bash
curl -X PUT http://localhost:8000/api/tasks/{task_id} \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "assignee_ids": ["user-id-1", "user-id-2"]
  }'
```

### Generate AI Tasks
```bash
curl -X POST http://localhost:8000/api/ai/generate-tasks \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "project-123",
    "prompt": "Build a mobile app with authentication",
    "number_of_tasks": 5
  }'
```

### Connect WebSocket (JavaScript)
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/user-id');

ws.onmessage = (event) => {
  console.log('Real-time update:', JSON.parse(event.data));
};
```

---

## 📦 What's Included

✅ Complete FastAPI application  
✅ PostgreSQL database with 13 tables  
✅ JWT authentication  
✅ 30+ API endpoints  
✅ WebSocket support  
✅ Groq AI integration  
✅ Docker & Docker Compose  
✅ Complete documentation  
✅ Database schema  
✅ Example API calls  

---

## 🎓 Documentation Files

Located in `backend/`:
- **README.md** - Full feature documentation
- **SETUP.md** - Detailed setup guide
- **DATABASE_TABLES_REFERENCE.md** - All 13 tables explained
- **BACKEND_COMPLETE.md** - Complete overview
- **API_INTEGRATION_GUIDE.py** - Frontend examples
- **database_schema.sql** - SQL schema

---

## 🔐 Security Reminders

### For Development (Current)
- ✅ DEBUG=True (OK for dev)
- ✅ SECRET_KEY simple (OK for dev)
- ✅ CORS allows localhost (OK for dev)

### For Production (Later)
- ⚠️ Change SECRET_KEY to strong random string
- ⚠️ Set DEBUG=False
- ⚠️ Use HTTPS
- ⚠️ Restrict CORS origins
- ⚠️ Use strong database password
- ⚠️ Keep API keys secret

---

## 📞 Quick Reference

| Need | Command |
|------|---------|
| Start API | `uvicorn main:app --reload` |
| Stop API | Ctrl+C |
| View docs | Visit http://localhost:8000/docs |
| View logs | `docker-compose logs -f backend` |
| Database | `docker-compose up -d postgres` |
| Rebuild docker | `docker-compose build` |
| Remove containers | `docker-compose down` |
| Reset database | `docker volume rm project-flow_postgres_data` |

---

## ✨ You're All Set!

Everything is ready to go. Start with:

```bash
docker-compose up
```

Or run locally:
```bash
uvicorn main:app --reload
```

Then open: **http://localhost:8000/docs** to explore the API!

---

**Questions?** Check the documentation files:
- Setup issues → SETUP.md
- Database info → DATABASE_TABLES_REFERENCE.md
- API details → README.md or visit /docs

**Happy building!** 🚀
