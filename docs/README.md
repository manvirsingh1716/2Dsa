# Manim Video Generator

> AI-powered platform to generate mathematical animations from natural language using Manim and Google Gemini

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)
[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://www.python.org/)
[![Manim](https://img.shields.io/badge/Manim-Community-orange)](https://www.manim.community/)

## 🎯 Overview

Manim Video Generator is a monorepo project that allows users to create stunning mathematical animations by simply describing what they want in natural language. The system uses Google Gemini AI via LangChain to generate Manim code, validates it, compiles it, and returns a beautiful animated video.

### Key Features

- 🤖 **AI-Powered Code Generation**: Converts natural language to Manim code using Google Gemini
- 🔄 **Self-Correcting Agent**: Automatically fixes errors with retry mechanism
- ✅ **Code Validation**: AST-based validation for security and correctness
- 🎬 **Real-time Progress**: WebSocket updates during video generation
- 📚 **Template Library**: Curated prompt templates for common animations
- 💾 **Database Storage**: Stores successful generations for learning
- 🐳 **Containerized**: Full Docker support for easy deployment
- 🔒 **Sandboxed Execution**: Safe code execution in isolated containers

## 🏗️ Architecture

```
┌─────────────────┐
│   Next.js App   │ ← Frontend (TypeScript, React, Tailwind)
└────────┬────────┘
         │ HTTP/WS
         ▼
┌─────────────────┐
│  Flask API      │ ← Backend (Python, LangChain, Gemini)
└────────┬────────┘
         │
    ┌────┴────┬────────┬──────────┐
    ▼         ▼        ▼          ▼
┌────────┐ ┌──────┐ ┌──────┐ ┌────────┐
│Postgres│ │Redis │ │Celery│ │ MinIO  │
└────────┘ └──────┘ └──────┘ └────────┘
```

## 📁 Project Structure

```
manim-video-generator/
├── apps/
│   ├── web/              # Next.js frontend
│   └── api/              # Flask backend
├── packages/             # Shared packages
├── infrastructure/       # Docker, K8s configs
├── docs/                 # Documentation
│   ├── ARCHITECTURE.md   # System architecture
│   ├── FRONTEND.md       # Frontend guide
│   ├── BACKEND.md        # Backend guide
│   └── AGENT.md          # AI agent guide
└── README.md            # This file
```

## 🚀 Quick Start

### Prerequisites

- Node.js 20+
- Python 3.11+
- Docker & Docker Compose
- pnpm (recommended) or npm
- Google Gemini API key

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/manim-video-generator.git
cd manim-video-generator
```

2. **Set up environment variables**
```bash
# Frontend
cp apps/web/.env.example apps/web/.env.local
# Edit apps/web/.env.local with your values

# Backend
cp apps/api/.env.example apps/api/.env
# Edit apps/api/.env with your values
# Add your GEMINI_API_KEY here
```

3. **Install dependencies**
```bash
# Install frontend dependencies
cd apps/web
pnpm install

# Install backend dependencies
cd ../api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

4. **Start with Docker Compose (Recommended)**
```bash
# From project root
docker-compose up -d
```

This starts:
- Frontend at http://localhost:3000
- Backend API at http://localhost:5000
- PostgreSQL at localhost:5432
- Redis at localhost:6379
- MinIO at http://localhost:9000

5. **Or start services individually**

```bash
# Terminal 1 - Database
docker-compose up postgres redis minio

# Terminal 2 - Backend
cd apps/api
python -m flask run

# Terminal 3 - Celery Worker
cd apps/api
celery -A src.core.celery_app worker --loglevel=info

# Terminal 4 - Frontend
cd apps/web
pnpm dev
```

6. **Initialize database**
```bash
cd apps/api
alembic upgrade head
python scripts/seed_templates.py
```

7. **Visit http://localhost:3000** 🎉

## 🎬 Usage

### Basic Usage

1. Navigate to the generation page
2. Enter your prompt: *"Create an animation showing a circle transforming into a square"*
3. Click "Generate Video"
4. Watch real-time progress
5. View and download your video!

### Example Prompts

- "Visualize the Pythagorean theorem with colored squares"
- "Animate a sine wave moving across the screen"
- "Show the fibonacci sequence spiraling outward"
- "Create a pendulum swinging back and forth"
- "Display text that writes itself letter by letter"

## 🛠️ Development

### Frontend Development

```bash
cd apps/web

# Development server
pnpm dev

# Build
pnpm build

# Test
pnpm test

# Lint
pnpm lint
```

See [FRONTEND.md](docs/FRONTEND.md) for detailed documentation.

### Backend Development

```bash
cd apps/api

# Activate virtual environment
source venv/bin/activate

# Run development server
flask run --debug

# Run tests
pytest

# Format code
black src/
isort src/

# Type checking
mypy src/
```

See [BACKEND.md](docs/BACKEND.md) for detailed documentation.

### Database Migrations

```bash
cd apps/api

# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## 🧪 Testing

### Frontend Tests
```bash
cd apps/web
pnpm test              # Unit tests
pnpm test:e2e          # E2E tests
pnpm test:coverage     # Coverage report
```

### Backend Tests
```bash
cd apps/api
pytest                        # All tests
pytest tests/unit/            # Unit tests only
pytest tests/integration/     # Integration tests
pytest --cov=src              # With coverage
```

## 📚 Documentation

- [Architecture Overview](docs/ARCHITECTURE.md) - System design and components
- [Frontend Guide](docs/FRONTEND.md) - Next.js app structure and development
- [Backend Guide](docs/BACKEND.md) - Flask API, services, and database
- [AI Agent Guide](docs/AGENT.md) - LangChain and Gemini integration

## 🔧 Configuration

### Frontend Configuration

```env
# apps/web/.env.local
NEXT_PUBLIC_API_URL=http://localhost:5000/api/v1
NEXT_PUBLIC_WS_URL=ws://localhost:5000/ws
NEXT_PUBLIC_APP_NAME="Manim Video Generator"
```

### Backend Configuration

```env
# apps/api/.env
DATABASE_URL=postgresql://user:password@localhost:5432/manim_db
REDIS_URL=redis://localhost:6379/0
GEMINI_API_KEY=your_gemini_api_key_here
S3_BUCKET=manim-videos
SECRET_KEY=your_secret_key_here
```

## 🚢 Deployment

### Docker Production Build

```bash
# Build images
docker-compose -f docker-compose.prod.yml build

# Deploy
docker-compose -f docker-compose.prod.yml up -d
```

### Cloud Deployment

See [infrastructure/](infrastructure/) for:
- Kubernetes manifests
- Terraform configurations
- CI/CD workflows

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Code of Conduct
- Development workflow
- Pull request process
- Coding standards

## 📊 Project Status

- [x] Core infrastructure
- [x] AI agent with Gemini
- [x] Code validation
- [x] Manim compilation
- [x] Basic frontend
- [x] WebSocket support
- [x] Database integration
- [ ] User authentication
- [ ] Advanced RAG system
- [ ] Reinforcement learning
- [ ] Public API
- [ ] Mobile app

## 🐛 Known Issues

- Compilation timeout on very complex animations (working on optimization)
- WebSocket reconnection needs improvement
- Rate limiting not fully implemented

See [GitHub Issues](https://github.com/yourusername/manim-video-generator/issues) for more.

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Manim Community](https://www.manim.community/) - Amazing animation library
- [LangChain](https://python.langchain.com/) - AI framework
- [Google Gemini](https://deepmind.google/technologies/gemini/) - Powerful LLM
- [Cal.com](https://cal.com/) - Inspiration for project structure

## 📞 Support

- 📧 Email: support@example.com
- 💬 Discord: [Join our server](https://discord.gg/example)
- 🐦 Twitter: [@ManimGenerator](https://twitter.com/example)
- 📖 Docs: [docs.manimgenerator.com](https://example.com)

## 🌟 Star History

If you find this project useful, please consider giving it a star! ⭐

---

**Built with ❤️ by the Manim Generator Team**
