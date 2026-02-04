# SETUP.md - Complete Development Setup Guide

## Overview

This guide provides step-by-step instructions for setting up the Manim Video Generator development environment. Follow these instructions to get the project running on your local machine.

## System Requirements

### Minimum Requirements
- **OS**: Linux, macOS, or Windows 10/11 with WSL2
- **CPU**: 4 cores
- **RAM**: 8 GB
- **Storage**: 10 GB free space
- **Internet**: Required for package downloads and API calls

### Recommended Requirements
- **CPU**: 8+ cores
- **RAM**: 16 GB+
- **Storage**: 20 GB+ SSD
- **GPU**: Optional, speeds up video rendering

## Prerequisites Installation

### 1. Install Node.js and pnpm

```bash
# Using nvm (recommended)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 20
nvm use 20

# Install pnpm
npm install -g pnpm
```

### 2. Install Python

```bash
# On Ubuntu/Debian
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# On macOS
brew install python@3.11

# Verify installation
python3.11 --version
```

### 3. Install Docker

```bash
# On Ubuntu
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# On macOS
brew install --cask docker

# Verify installation
docker --version
docker-compose --version
```

### 4. Install PostgreSQL Client (Optional for local dev)

```bash
# On Ubuntu/Debian
sudo apt install postgresql-client

# On macOS
brew install postgresql
```

## Project Setup

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/manim-video-generator.git
cd manim-video-generator
```

### Step 2: Environment Configuration

#### Backend Environment Setup

```bash
cd apps/api

# Create .env file
cp .env.example .env

# Edit .env file
nano .env  # or use your preferred editor
```

**Required .env variables:**

```env
# Application
APP_NAME="Manim Video Generator"
DEBUG=True
ENV=development

# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/manim_db

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# AI Services
GEMINI_API_KEY=your_gemini_api_key_here  # Get from https://makersuite.google.com/app/apikey

# Manim
MANIM_OUTPUT_DIR=/tmp/manim_output
MANIM_TIMEOUT=300
USE_DOCKER_SANDBOX=true

# Storage (MinIO for local development)
STORAGE_TYPE=s3
S3_BUCKET=manim-videos
S3_ENDPOINT=http://localhost:9000
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin

# Security
SECRET_KEY=your-secret-key-change-this-in-production

# CORS
ALLOWED_ORIGINS=http://localhost:3000
```

#### Frontend Environment Setup

```bash
cd ../web

# Create .env.local file
cp .env.example .env.local

# Edit .env.local file
nano .env.local
```

**Required .env.local variables:**

```env
NEXT_PUBLIC_API_URL=http://localhost:5000/api/v1
NEXT_PUBLIC_WS_URL=ws://localhost:5000/ws
NEXT_PUBLIC_APP_NAME="Manim Video Generator"
NEXT_PUBLIC_MAX_VIDEO_SIZE=50
NEXT_PUBLIC_ENABLE_ANALYTICS=false
```

### Step 3: Install Dependencies

#### Backend Dependencies

```bash
cd apps/api

# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements/dev.txt

# Install Manim
pip install manim

# Verify Manim installation
manim --version
```

#### Frontend Dependencies

```bash
cd apps/web

# Install dependencies
pnpm install

# Or if you prefer npm
npm install
```

### Step 4: Database Setup

#### Option A: Using Docker (Recommended)

```bash
# From project root
docker-compose up -d postgres redis minio

# Wait for services to be ready (about 30 seconds)
sleep 30
```

#### Option B: Local Installation

```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Create database
sudo -u postgres createdb manim_db

# Install Redis
sudo apt install redis-server
sudo systemctl start redis-server
```

#### Run Migrations

```bash
cd apps/api
source venv/bin/activate

# Run migrations
alembic upgrade head

# Seed initial data
python scripts/seed_templates.py
```

### Step 5: Verify Installation

#### Check Backend

```bash
cd apps/api
source venv/bin/activate

# Test imports
python -c "import flask; import manim; import langchain; print('✓ All imports successful')"

# Start development server
flask run --debug
```

Expected output:
```
 * Serving Flask app 'src.main'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

#### Check Frontend

```bash
cd apps/web

# Start development server
pnpm dev
```

Expected output:
```
  ▲ Next.js 14.x.x
  - Local:        http://localhost:3000
  - Ready in Xs
```

#### Check Celery Worker

```bash
cd apps/api
source venv/bin/activate

# Start Celery worker
celery -A src.core.celery_app worker --loglevel=info
```

Expected output:
```
-------------- celery@hostname v5.x.x
--- ***** -----
-- ******* ---- Linux-x.x.x
- *** --- * ---
- ** ----------
...
[tasks]
  . src.tasks.video_generation.generate_video_task
```

## Development Workflow

### Starting Development Environment

```bash
# Terminal 1 - Infrastructure
docker-compose up postgres redis minio

# Terminal 2 - Backend
cd apps/api
source venv/bin/activate
flask run --debug

# Terminal 3 - Celery Worker
cd apps/api
source venv/bin/activate
celery -A src.core.celery_app worker --loglevel=info

# Terminal 4 - Frontend
cd apps/web
pnpm dev
```

### Accessing Services

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **API Docs**: http://localhost:5000/docs
- **MinIO Console**: http://localhost:9001 (admin/minioadmin)
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

## Testing Setup

### Backend Tests

```bash
cd apps/api
source venv/bin/activate

# Install test dependencies (already in dev.txt)
pip install pytest pytest-cov pytest-asyncio

# Run tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_validator.py
```

### Frontend Tests

```bash
cd apps/web

# Run unit tests
pnpm test

# Run E2E tests
pnpm test:e2e

# Run with coverage
pnpm test:coverage
```

## IDE Setup

### VS Code Recommended Extensions

Create `.vscode/extensions.json`:

```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.vscode-pylance",
    "ms-python.black-formatter",
    "dbaeumer.vscode-eslint",
    "esbenp.prettier-vscode",
    "bradlc.vscode-tailwindcss",
    "formulahendry.auto-rename-tag",
    "ms-azuretools.vscode-docker",
    "redhat.vscode-yaml",
    "GitHub.copilot"
  ]
}
```

### VS Code Settings

Create `.vscode/settings.json`:

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/apps/api/venv/bin/python",
  "python.formatting.provider": "black",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": false,
  "python.linting.flake8Enabled": true,
  "editor.formatOnSave": true,
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter",
    "editor.codeActionsOnSave": {
      "source.organizeImports": true
    }
  },
  "[typescript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "[typescriptreact]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "tailwindCSS.experimental.classRegex": [
    ["cva\\(([^)]*)\\)", "[\"'`]([^\"'`]*).*?[\"'`]"],
    ["cn\\(([^)]*)\\)", "(?:'|\"|`)([^']*)(?:'|\"|`)"]
  ]
}
```

## Troubleshooting

### Common Issues

#### 1. Port Already in Use

```bash
# Check what's using the port
sudo lsof -i :3000  # Frontend
sudo lsof -i :5000  # Backend

# Kill the process
kill -9 <PID>
```

#### 2. Database Connection Error

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

#### 3. Manim Not Found

```bash
# Reinstall Manim
pip uninstall manim
pip install manim

# Or install from conda
conda install -c conda-forge manim
```

#### 4. Permission Denied (Docker)

```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Log out and back in, or run:
newgrp docker
```

#### 5. Module Import Errors

```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements/dev.txt --force-reinstall
```

### Getting Help

If you encounter issues:

1. Check the logs:
   - Backend: `tail -f apps/api/logs/app.log`
   - Frontend: Check browser console
   - Docker: `docker-compose logs -f`

2. Search existing issues: GitHub Issues

3. Ask for help: Discord community

## Next Steps

1. Read the [ARCHITECTURE.md](ARCHITECTURE.md) for system overview
2. Review [FRONTEND.md](FRONTEND.md) for frontend development
3. Review [BACKEND.md](BACKEND.md) for backend development
4. Review [AGENT.md](AGENT.md) for AI integration
5. Start building! 🚀

## Useful Commands

### Docker

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f [service_name]

# Rebuild services
docker-compose build --no-cache

# Remove all containers and volumes
docker-compose down -v
```

### Database

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# View migration history
alembic history
```

### Frontend

```bash
# Development
pnpm dev

# Build
pnpm build

# Production server
pnpm start

# Lint
pnpm lint

# Format
pnpm format
```

### Backend

```bash
# Run server
flask run

# Run with auto-reload
flask run --debug

# Run tests
pytest

# Format code
black src/

# Sort imports
isort src/

# Type check
mypy src/
```

## Security Considerations

1. **Never commit .env files** - Already in .gitignore
2. **Change default secrets** in production
3. **Use strong database passwords**
4. **Keep dependencies updated**: `pip list --outdated`, `pnpm outdated`
5. **Review security advisories**: `pnpm audit`, `pip-audit`

## Performance Tips

1. **Use Docker for sandboxed Manim execution** - Already configured
2. **Enable Redis caching** for frequently accessed data
3. **Use CDN** for video delivery in production
4. **Optimize database queries** with proper indexes
5. **Scale Celery workers** horizontally as needed

---

**Setup complete! Happy coding! 🎉**
