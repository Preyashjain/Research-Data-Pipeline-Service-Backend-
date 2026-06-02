#!/bin/bash

# Research Data Pipeline & Service Backend - Quick Start Guide
# This script helps you get started with the project

set -e

echo "🚀 Research Data Pipeline - Quick Start"
echo "======================================"
echo

# Check if we're in the right directory
if [ ! -f "wsgi.py" ]; then
    echo "❌ Error: Please run this from the research-data-pipeline directory"
    exit 1
fi

# Menu
echo "Choose an option:"
echo "1) Setup for Docker deployment (recommended)"
echo "2) Setup for local Python development"
echo "3) Run tests"
echo "4) View API documentation"
echo "5) View environment configuration"
echo
read -p "Enter your choice (1-5): " choice

case $choice in
    1)
        echo
        echo "🐳 Docker Setup"
        echo "==============="
        echo
        echo "Step 1: Copy environment template"
        cp -v .env.example .env
        echo
        echo "Step 2: Start services with Docker Compose"
        echo "  $ docker-compose up -d"
        echo
        echo "Step 3: Verify services are running"
        echo "  $ docker-compose ps"
        echo
        echo "Step 4: Check health endpoint"
        echo "  $ curl http://localhost:5000/health"
        echo
        echo "✅ To stop: docker-compose down"
        ;;
    2)
        echo
        echo "🐍 Local Python Setup"
        echo "===================="
        echo
        echo "Step 1: Create virtual environment"
        echo "  $ python3.11 -m venv venv"
        echo
        echo "Step 2: Activate virtual environment"
        echo "  $ source venv/bin/activate  # On Windows: venv\\Scripts\\activate"
        echo
        echo "Step 3: Install dependencies"
        echo "  $ pip install -r requirements.txt"
        echo
        echo "Step 4: Copy environment file"
        cp -v .env.example .env
        echo
        echo "Step 5: Update database URL in .env"
        echo "  DATABASE_URL=postgresql://user:password@localhost:5432/research_data"
        echo
        echo "Step 6: Create PostgreSQL database"
        echo "  $ createdb research_data"
        echo "  $ psql research_data < docker/init.sql"
        echo
        echo "Step 7: Run application"
        echo "  $ python wsgi.py"
        echo
        echo "✅ Application will be available at http://localhost:5000"
        ;;
    3)
        echo
        echo "🧪 Running Tests"
        echo "================"
        echo
        echo "Make sure you have pytest installed:"
        echo "  $ pip install -r requirements.txt"
        echo
        echo "Run all tests:"
        echo "  $ pytest tests/ -v"
        echo
        echo "Run with coverage:"
        echo "  $ pytest tests/ -v --cov=app"
        echo
        echo "Run specific test file:"
        echo "  $ pytest tests/test_ingest.py -v"
        ;;
    4)
        echo
        echo "📖 API Documentation"
        echo "===================="
        echo
        cat << 'EOF'
Health Check:
  GET /health
  
Data Ingestion:
  POST /ingest
  Body: {
    "id": "record-id",
    "source": "source_system",
    "payload": "raw data text",
    "timestamp": "2024-01-01T00:00:00Z",
    "consent": true
  }

Metadata Processing:
  POST /metadata/process
  Body: {"record_id": "uuid"}
  
Batch Metadata:
  POST /metadata/batch-process
  Body: {"record_ids": ["uuid1", "uuid2"]}

See README.md for complete API documentation
EOF
        ;;
    5)
        echo
        echo "🔐 Environment Configuration"
        echo "==========================="
        echo
        cat << 'EOF'
Environment variables (from .env):

DATABASE_URL              - PostgreSQL connection string
FLASK_ENV                 - Flask environment (development/production)
FLASK_DEBUG              - Enable debug mode (True/False)
SECRET_KEY               - Flask session secret key
OPENAI_API_KEY           - OpenAI API key (optional)
HOST                     - Server host (default: 0.0.0.0)
PORT                     - Server port (default: 5000)

Copy .env.example to .env and edit as needed.
Never commit .env to version control!
EOF
        echo
        cat .env.example
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

echo
echo "📚 For more information, see README.md"
echo "✨ Happy developing!"
