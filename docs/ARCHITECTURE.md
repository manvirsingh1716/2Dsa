# Manim Video Generator - System Architecture

## Overview

A full-stack application that generates mathematical animations using Manim through natural language prompts. The system uses AI to convert user descriptions into Manim code, validates it, and returns rendered videos.

## Tech Stack

### Frontend
- **Framework**: Next.js 14+ (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State Management**: React Query for server state, Zustand for client state
- **API Communication**: Axios with interceptors
- **UI Components**: shadcn/ui
- **Video Player**: React Player

### Backend
- **Framework**: Flask (Python 3.11+)
- **AI Integration**: LangChain + Google Gemini API
- **Video Generation**: Manim Community Edition
- **Validation**: Python AST parsing, custom validators
- **Task Queue**: Celery with Redis
- **Containerization**: Docker & Docker Compose

### Database
- **Primary DB**: PostgreSQL 15+
- **Schema Management**: Alembic (SQLAlchemy)
- **Caching**: Redis
- **Object Storage**: MinIO (S3-compatible) or AWS S3

### Infrastructure
- **Container Orchestration**: Docker Compose (dev), Kubernetes (production)
- **Reverse Proxy**: Nginx
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack (Elasticsearch, Logstash, Kibana)

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (Next.js)                   │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐   │
│  │   Editor    │  │    Gallery   │  │  Video Player   │   │
│  │  Component  │  │   Component  │  │    Component    │   │
│  └─────────────┘  └──────────────┘  └─────────────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/WebSocket
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                     API Gateway (Nginx)                      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend Services (Flask)                  │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐   │
│  │  API Server │  │  AI Service  │  │  Video Service  │   │
│  │   (REST)    │  │  (LangChain) │  │    (Manim)      │   │
│  └─────────────┘  └──────────────┘  └─────────────────┘   │
│                                                              │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐   │
│  │   Celery    │  │  Validator   │  │    Storage      │   │
│  │   Worker    │  │   Service    │  │    Service      │   │
│  └─────────────┘  └──────────────┘  └─────────────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                      Data Layer                              │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐   │
│  │ PostgreSQL  │  │    Redis     │  │  MinIO/S3       │   │
│  │  (Metadata) │  │   (Cache)    │  │   (Videos)      │   │
│  └─────────────┘  └──────────────┘  └─────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Video Generation Flow

```
User Input → Frontend Validation → API Request → Queue Job
                                                      ↓
                                            Celery Worker Picks Up
                                                      ↓
                                    AI Service (Gemini via LangChain)
                                                      ↓
                                    Generate Manim Code (Python)
                                                      ↓
                                         Validate Code (AST)
                                                      ↓
                                    ┌─────────────────┴─────────────┐
                                    │                               │
                                Error?                           Success
                                    │                               │
                            Retry (max 3x)                    Compile Code
                                    │                               │
                            Update Prompt                    Execute Manim
                                    │                               │
                                    └──────────────┐                │
                                                   ▼                ▼
                                            Store Error      Generate Video
                                                                    │
                                                             Upload to Storage
                                                                    │
                                                          Save Metadata to DB
                                                                    │
                                                          Notify Frontend (WS)
                                                                    │
                                                          Return Video URL
```

### 2. Reinforcement Learning Flow (Future)

```
User Rates Video → Store Rating → Aggregate Feedback
                                          ↓
                            Successful Prompts + Code Pairs
                                          ↓
                            Fine-tuning Dataset / Vector DB
                                          ↓
                        Improve Prompt Engineering / RAG
```

## Directory Structure

```
manim-video-generator/
├── apps/
│   ├── web/                          # Next.js frontend
│   │   ├── src/
│   │   │   ├── app/                  # App router pages
│   │   │   ├── components/           # React components
│   │   │   ├── hooks/                # Custom hooks
│   │   │   ├── lib/                  # Utilities
│   │   │   ├── services/             # API services
│   │   │   ├── store/                # State management
│   │   │   └── types/                # TypeScript types
│   │   ├── public/                   # Static assets
│   │   ├── next.config.js
│   │   ├── tailwind.config.ts
│   │   └── package.json
│   │
│   └── api/                          # Flask backend
│       ├── src/
│       │   ├── api/                  # API routes
│       │   ├── services/             # Business logic
│       │   │   ├── ai/               # LangChain + Gemini
│       │   │   ├── manim/            # Manim compilation
│       │   │   ├── validator/        # Code validation
│       │   │   └── storage/          # File storage
│       │   ├── models/               # Database models
│       │   ├── schemas/              # Pydantic schemas
│       │   ├── core/                 # Config, deps
│       │   ├── tasks/                # Celery tasks
│       │   └── utils/                # Utilities
│       ├── tests/                    # Test suite
│       ├── alembic/                  # DB migrations
│       ├── docker/
│       │   ├── Dockerfile
│       │   └── docker-compose.yml
│       ├── requirements.txt
│       └── pyproject.toml
│
├── packages/                         # Shared packages
│   ├── types/                        # Shared TypeScript types
│   ├── eslint-config/                # Shared ESLint config
│   └── tsconfig/                     # Shared TS config
│
├── infrastructure/                   # Infrastructure as Code
│   ├── docker/
│   │   └── docker-compose.yml        # Full stack compose
│   ├── kubernetes/                   # K8s manifests
│   └── terraform/                    # Cloud infrastructure
│
├── docs/                             # Documentation
│   ├── ARCHITECTURE.md               # This file
│   ├── FRONTEND.md                   # Frontend guide
│   ├── BACKEND.md                    # Backend guide
│   ├── AGENT.md                      # AI agent guide
│   └── API.md                        # API documentation
│
├── .github/                          # GitHub workflows
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
│
├── turbo.json                        # Turborepo config
├── package.json                      # Root package.json
├── pnpm-workspace.yaml               # PNPM workspace
└── README.md                         # Project README
```

## Key Components

### Frontend Components

1. **CodeEditor**: Monaco-based editor for input prompts
2. **VideoPlayer**: Renders generated videos with controls
3. **Gallery**: Displays user's video history
4. **StatusIndicator**: Real-time generation progress
5. **PromptLibrary**: Curated prompt templates

### Backend Services

1. **AIService**: Manages LangChain + Gemini integration
2. **ManimService**: Compiles and renders Manim code
3. **ValidatorService**: Validates Python/Manim code
4. **StorageService**: Handles S3/MinIO operations
5. **CeleryWorker**: Asynchronous task processing

### Database Schema

```sql
-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Videos table
CREATE TABLE videos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    prompt TEXT NOT NULL,
    manim_code TEXT NOT NULL,
    video_url VARCHAR(500),
    status VARCHAR(50), -- pending, processing, completed, failed
    error_message TEXT,
    duration INTEGER, -- in seconds
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Generation attempts (for AI improvement)
CREATE TABLE generation_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    video_id UUID REFERENCES videos(id),
    attempt_number INTEGER,
    generated_code TEXT,
    validation_error TEXT,
    gemini_response JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Prompt templates (curated examples)
CREATE TABLE prompt_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    prompt TEXT NOT NULL,
    manim_code TEXT NOT NULL,
    category VARCHAR(100),
    is_public BOOLEAN DEFAULT true,
    usage_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_videos_user_id ON videos(user_id);
CREATE INDEX idx_videos_status ON videos(status);
CREATE INDEX idx_videos_created_at ON videos(created_at DESC);
CREATE INDEX idx_generation_attempts_video_id ON generation_attempts(video_id);
```

## API Endpoints

### Core Endpoints

```
POST   /api/v1/videos/generate          # Generate video from prompt
GET    /api/v1/videos/:id                # Get video details
GET    /api/v1/videos                    # List user's videos
DELETE /api/v1/videos/:id                # Delete video
POST   /api/v1/videos/:id/rate           # Rate video quality

GET    /api/v1/templates                 # List prompt templates
GET    /api/v1/templates/:id             # Get template details

GET    /api/v1/status/:jobId             # Get job status
WS     /api/v1/ws                         # WebSocket for real-time updates
```

## Security Considerations

1. **Code Execution Sandboxing**: Run Manim in isolated Docker containers
2. **Rate Limiting**: Prevent abuse of AI API
3. **Input Validation**: Sanitize all user inputs
4. **Authentication**: JWT-based auth (future)
5. **CORS**: Properly configured for frontend domain
6. **Environment Variables**: Secrets in .env files, never committed

## Performance Optimizations

1. **Caching**: Redis for frequently accessed data
2. **CDN**: CloudFront/Cloudflare for video delivery
3. **Database Indexing**: Optimized queries
4. **Lazy Loading**: Frontend pagination
5. **Worker Scaling**: Horizontal scaling of Celery workers
6. **Connection Pooling**: Database connection management

## Monitoring & Observability

1. **Metrics**: Prometheus for system metrics
2. **Dashboards**: Grafana for visualization
3. **Logging**: Structured logging with ELK stack
4. **Tracing**: OpenTelemetry for distributed tracing
5. **Alerts**: PagerDuty integration for critical issues

## Deployment Strategy

### Development
```bash
docker-compose up  # All services locally
```

### Staging
```bash
# Kubernetes cluster with reduced resources
kubectl apply -f infrastructure/kubernetes/staging/
```

### Production
```bash
# Auto-scaling Kubernetes cluster
kubectl apply -f infrastructure/kubernetes/production/
```

## Future Enhancements

1. **Multi-modal Input**: Support images, sketches as input
2. **Collaborative Editing**: Real-time collaboration
3. **Version Control**: Track prompt/code iterations
4. **Advanced Analytics**: Usage patterns, popular styles
5. **Fine-tuned Model**: Custom model trained on user data
6. **Export Options**: Different formats (MP4, GIF, WebM)
7. **Social Features**: Share, like, remix videos
8. **API Access**: Public API for developers

## Development Workflow

1. **Branch Strategy**: GitFlow (main, develop, feature/*, hotfix/*)
2. **Code Review**: Required before merge
3. **CI/CD**: Automated testing and deployment
4. **Versioning**: Semantic versioning (SemVer)
5. **Documentation**: Keep docs in sync with code

## Testing Strategy

1. **Frontend**: Jest + React Testing Library
2. **Backend**: Pytest with fixtures
3. **E2E**: Playwright
4. **Integration**: Docker-based integration tests
5. **Load Testing**: k6 for performance testing

## Contributing Guidelines

See CONTRIBUTING.md for:
- Code style guide
- Pull request process
- Commit message conventions
- Development setup
