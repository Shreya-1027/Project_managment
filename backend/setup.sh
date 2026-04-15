#!/bin/bash

# Project Flow Backend - Quick Setup Script

echo "==========================================="
echo "Project Flow Backend - Setup Script"
echo "==========================================="
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.11+"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install requirements
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Copy .env file if not exists
if [ ! -f .env ]; then
    echo "🔧 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration:"
    echo "   - DATABASE_URL"
    echo "   - SECRET_KEY"
    echo "   - GROQ_API_KEY"
fi

echo ""
echo "==========================================="
echo "✅ Setup completed successfully!"
echo "==========================================="
echo ""
echo "Next steps:"
echo "1. Update .env file with your settings"
echo "2. Setup PostgreSQL database:"
echo "   - Using Docker: docker-compose up -d postgres"
echo "   - Manual: CREATE DATABASE project_flow_db;"
echo "3. Run the backend:"
echo "   - uvicorn main:app --reload"
echo ""
echo "API will be available at: http://localhost:8000"
echo "Docs: http://localhost:8000/docs"
echo ""
