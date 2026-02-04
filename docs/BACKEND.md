# Backend Documentation - Manim Video Generator

## Overview

Flask-based Python backend that processes video generation requests using LangChain and Google Gemini API. The system validates and compiles Manim code, handles asynchronous task processing with Celery, and manages video storage.

## Tech Stack

- **Framework**: Flask 3.0+
- **Language**: Python 3.11+
- **AI Integration**: LangChain 0.1+ with Google Gemini API
- **Video Generation**: Manim Community Edition
- **Task Queue**: Celery 5.3+ with Redis broker
- **Database**: PostgreSQL 15+ with SQLAlchemy 2.0+
- **Validation**: Python AST, custom validators
- **Storage**: MinIO (S3-compatible) or AWS S3
- **API Documentation**: Flask-RESTX (Swagger)
- **Testing**: Pytest, pytest-asyncio
- **Code Quality**: Black, Flake8, MyPy, isort

## Project Structure

```
apps/api/
├── src/
│   ├── __init__.py
│   ├── main.py                       # Application entry point
│   ├── wsgi.py                       # WSGI entry point
│   │
│   ├── api/                          # API routes
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── videos.py             # Video endpoints
│   │   │   ├── templates.py          # Template endpoints
│   │   │   ├── status.py             # Status endpoints
│   │   │   └── health.py             # Health check
│   │   └── deps.py                   # Route dependencies
│   │
│   ├── services/                     # Business logic
│   │   ├── __init__.py
│   │   ├── ai/
│   │   │   ├── __init__.py
│   │   │   ├── gemini_service.py     # Gemini API integration
│   │   │   ├── langchain_agent.py    # LangChain agent
│   │   │   ├── prompt_builder.py     # Prompt engineering
│   │   │   └── retry_handler.py      # Retry logic for failed generations
│   │   ├── manim/
│   │   │   ├── __init__.py
│   │   │   ├── compiler.py           # Manim compilation
│   │   │   ├── sandbox.py            # Sandboxed execution
│   │   │   └── renderer.py           # Video rendering
│   │   ├── validator/
│   │   │   ├── __init__.py
│   │   │   ├── code_validator.py     # Python/Manim code validation
│   │   │   ├── ast_analyzer.py       # AST-based analysis
│   │   │   └── security_checker.py   # Security validation
│   │   ├── storage/
│   │   │   ├── __init__.py
│   │   │   ├── s3_storage.py         # S3/MinIO storage
│   │   │   └── local_storage.py      # Local file storage
│   │   └── video_service.py          # Video orchestration
│   │
│   ├── models/                       # Database models
│   │   ├── __init__.py
│   │   ├── base.py                   # Base model
│   │   ├── user.py                   # User model
│   │   ├── video.py                  # Video model
│   │   ├── generation_attempt.py     # Generation attempt model
│   │   └── template.py               # Template model
│   │
│   ├── schemas/                      # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── video.py                  # Video schemas
│   │   ├── template.py               # Template schemas
│   │   └── common.py                 # Common schemas
│   │
│   ├── core/                         # Core configuration
│   │   ├── __init__.py
│   │   ├── config.py                 # Configuration management
│   │   ├── database.py               # Database connection
│   │   ├── redis.py                  # Redis connection
│   │   ├── celery_app.py             # Celery configuration
│   │   ├── security.py               # Security utilities
│   │   └── logging.py                # Logging configuration
│   │
│   ├── tasks/                        # Celery tasks
│   │   ├── __init__.py
│   │   ├── video_generation.py       # Video generation task
│   │   ├── cleanup.py                # Cleanup tasks
│   │   └── analytics.py              # Analytics tasks
│   │
│   ├── utils/                        # Utilities
│   │   ├── __init__.py
│   │   ├── decorators.py             # Custom decorators
│   │   ├── exceptions.py             # Custom exceptions
│   │   ├── validators.py             # Input validators
│   │   └── helpers.py                # Helper functions
│   │
│   └── websocket/                    # WebSocket handlers
│       ├── __init__.py
│       ├── server.py                 # WebSocket server
│       └── handlers.py               # Message handlers
│
├── tests/                            # Test suite
│   ├── __init__.py
│   ├── conftest.py                   # Pytest configuration
│   ├── unit/
│   │   ├── test_validator.py
│   │   ├── test_gemini_service.py
│   │   └── test_manim_compiler.py
│   ├── integration/
│   │   ├── test_video_generation.py
│   │   └── test_storage.py
│   └── fixtures/
│       ├── sample_prompts.py
│       └── sample_code.py
│
├── alembic/                          # Database migrations
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
│
├── docker/
│   ├── Dockerfile                    # Main Dockerfile
│   ├── Dockerfile.worker             # Celery worker Dockerfile
│   ├── docker-compose.yml            # Docker Compose config
│   └── entrypoint.sh                 # Container entrypoint
│
├── scripts/
│   ├── init_db.py                    # Database initialization
│   ├── seed_templates.py             # Seed template data
│   └── cleanup_old_videos.py         # Cleanup script
│
├── requirements/
│   ├── base.txt                      # Base requirements
│   ├── dev.txt                       # Development requirements
│   └── prod.txt                      # Production requirements
│
├── .env.example                      # Environment variables template
├── alembic.ini                       # Alembic configuration
├── pytest.ini                        # Pytest configuration
├── pyproject.toml                    # Python project configuration
├── requirements.txt                  # Main requirements file
└── README.md
```

## Core Services

### 1. Gemini Service (AI Integration)

```python
# src/services/ai/gemini_service.py
from typing import Dict, Optional
import google.generativeai as genai
from langchain.llms import GoogleGenerativeAI
from langchain.prompts import PromptTemplate
from src.core.config import settings
from src.utils.exceptions import AIGenerationError

class GeminiService:
    """Service for interacting with Google Gemini API via LangChain."""
    
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.llm = GoogleGenerativeAI(
            model="gemini-pro",
            temperature=0.7,
            max_tokens=2048,
        )
        self.prompt_template = self._load_prompt_template()
    
    def _load_prompt_template(self) -> PromptTemplate:
        """Load the prompt template for Manim code generation."""
        template = """You are an expert in Manim, the mathematical animation engine.
        
Generate Python code using Manim Community Edition to create the following animation:

User Request: {user_prompt}

Requirements:
1. Use only Manim Community Edition (manim) imports
2. Create a class that inherits from Scene
3. Include the construct() method
4. Use proper Manim objects (Circle, Square, Text, etc.)
5. Include animations (Create, FadeIn, Transform, etc.)
6. Code should be complete and runnable
7. Do not include any explanations, only return valid Python code
8. Do not use deprecated methods

Example structure:
```python
from manim import *

class MyScene(Scene):
    def construct(self):
        # Your animation code here
        circle = Circle()
        self.play(Create(circle))
        self.wait()
```

Generate the Manim code:"""
        
        return PromptTemplate(
            input_variables=["user_prompt"],
            template=template,
        )
    
    async def generate_manim_code(
        self, 
        user_prompt: str, 
        context: Optional[Dict] = None
    ) -> str:
        """
        Generate Manim code from user prompt.
        
        Args:
            user_prompt: The user's description of desired animation
            context: Additional context (previous attempts, errors, etc.)
            
        Returns:
            Generated Python/Manim code
            
        Raises:
            AIGenerationError: If generation fails
        """
        try:
            # Add context if this is a retry
            if context and context.get('previous_error'):
                enhanced_prompt = f"{user_prompt}\n\nPrevious attempt failed with error: {context['previous_error']}\nPlease fix the code."
            else:
                enhanced_prompt = user_prompt
            
            # Generate code using LangChain
            formatted_prompt = self.prompt_template.format(
                user_prompt=enhanced_prompt
            )
            
            response = await self.llm.ainvoke(formatted_prompt)
            
            # Extract code from response
            code = self._extract_code(response)
            
            return code
            
        except Exception as e:
            raise AIGenerationError(f"Failed to generate code: {str(e)}")
    
    def _extract_code(self, response: str) -> str:
        """Extract Python code from Gemini's response."""
        # Remove markdown code blocks if present
        if "```python" in response:
            code = response.split("```python")[1].split("```")[0]
        elif "```" in response:
            code = response.split("```")[1].split("```")[0]
        else:
            code = response
        
        return code.strip()
```

### 2. Code Validator Service

```python
# src/services/validator/code_validator.py
import ast
import re
from typing import Dict, List, Tuple
from src.utils.exceptions import ValidationError

class CodeValidator:
    """Validates generated Manim code for safety and correctness."""
    
    # Blacklisted imports and functions
    DANGEROUS_IMPORTS = {
        'os', 'sys', 'subprocess', 'eval', 'exec', 
        'compile', '__import__', 'open', 'file'
    }
    
    DANGEROUS_FUNCTIONS = {
        'eval', 'exec', 'compile', '__import__', 
        'open', 'input', 'raw_input'
    }
    
    REQUIRED_IMPORTS = ['manim']
    
    def validate(self, code: str) -> Tuple[bool, List[str]]:
        """
        Validate Manim code.
        
        Args:
            code: Python code to validate
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check if code is not empty
        if not code or not code.strip():
            errors.append("Code is empty")
            return False, errors
        
        # Parse AST
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            errors.append(f"Syntax error: {str(e)}")
            return False, errors
        
        # Validate imports
        import_errors = self._validate_imports(tree)
        errors.extend(import_errors)
        
        # Check for dangerous code
        security_errors = self._check_security(tree)
        errors.extend(security_errors)
        
        # Validate Manim structure
        structure_errors = self._validate_manim_structure(tree)
        errors.extend(structure_errors)
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    def _validate_imports(self, tree: ast.AST) -> List[str]:
        """Validate that imports are safe and required imports are present."""
        errors = []
        imports = set()
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split('.')[0])
                    if alias.name in self.DANGEROUS_IMPORTS:
                        errors.append(f"Dangerous import detected: {alias.name}")
            
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    base_module = node.module.split('.')[0]
                    imports.add(base_module)
                    if base_module in self.DANGEROUS_IMPORTS:
                        errors.append(f"Dangerous import detected: {node.module}")
        
        # Check for required imports
        if 'manim' not in imports:
            errors.append("Missing required import: manim")
        
        return errors
    
    def _check_security(self, tree: ast.AST) -> List[str]:
        """Check for dangerous function calls."""
        errors = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func_name = None
                
                if isinstance(node.func, ast.Name):
                    func_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    func_name = node.func.attr
                
                if func_name in self.DANGEROUS_FUNCTIONS:
                    errors.append(f"Dangerous function call detected: {func_name}")
        
        return errors
    
    def _validate_manim_structure(self, tree: ast.AST) -> List[str]:
        """Validate that code follows Manim structure requirements."""
        errors = []
        has_scene_class = False
        has_construct_method = False
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Check if class inherits from Scene
                for base in node.bases:
                    if isinstance(base, ast.Name) and 'Scene' in base.id:
                        has_scene_class = True
                        
                        # Check for construct method
                        for item in node.body:
                            if isinstance(item, ast.FunctionDef) and item.name == 'construct':
                                has_construct_method = True
        
        if not has_scene_class:
            errors.append("No Scene class found")
        
        if not has_construct_method:
            errors.append("No construct() method found in Scene class")
        
        return errors
```

### 3. Manim Compiler Service

```python
# src/services/manim/compiler.py
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Tuple
from src.core.config import settings
from src.utils.exceptions import CompilationError

class ManimCompiler:
    """Compiles and renders Manim code to video."""
    
    def __init__(self):
        self.output_dir = Path(settings.MANIM_OUTPUT_DIR)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    async def compile(
        self, 
        code: str, 
        scene_name: Optional[str] = None,
        quality: str = 'medium_quality'
    ) -> Tuple[str, str]:
        """
        Compile Manim code to video.
        
        Args:
            code: Python/Manim code to compile
            scene_name: Name of scene class (auto-detected if None)
            quality: Quality preset (low, medium, high, production)
            
        Returns:
            Tuple of (video_path, log_output)
            
        Raises:
            CompilationError: If compilation fails
        """
        # Create temporary directory for this compilation
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Write code to file
            code_file = temp_path / "scene.py"
            code_file.write_text(code)
            
            # Auto-detect scene name if not provided
            if not scene_name:
                scene_name = self._extract_scene_name(code)
            
            # Prepare manim command
            quality_flag = self._get_quality_flag(quality)
            output_path = temp_path / "output"
            
            cmd = [
                "manim",
                quality_flag,
                str(code_file),
                scene_name,
                "-o", "video.mp4",
                "--output_file", str(output_path),
                "--disable_caching",
                "--flush_cache"
            ]
            
            # Run manim in Docker container for sandboxing
            if settings.USE_DOCKER_SANDBOX:
                video_path, logs = await self._run_in_docker(cmd, code_file)
            else:
                video_path, logs = await self._run_local(cmd)
            
            return video_path, logs
    
    def _extract_scene_name(self, code: str) -> str:
        """Extract Scene class name from code."""
        import re
        match = re.search(r'class\s+(\w+)\s*\(\s*Scene\s*\)', code)
        if match:
            return match.group(1)
        raise CompilationError("Could not find Scene class in code")
    
    def _get_quality_flag(self, quality: str) -> str:
        """Get manim quality flag."""
        quality_map = {
            'low': '-ql',
            'medium': '-qm',
            'high': '-qh',
            'production': '-qp'
        }
        return quality_map.get(quality, '-qm')
    
    async def _run_local(self, cmd: List[str]) -> Tuple[str, str]:
        """Run manim command locally."""
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=settings.MANIM_TIMEOUT,
                check=True
            )
            
            # Find generated video file
            output_files = list(Path(settings.MANIM_OUTPUT_DIR).glob("**/*.mp4"))
            if not output_files:
                raise CompilationError("No video file generated")
            
            video_path = str(output_files[0])
            logs = result.stdout + result.stderr
            
            return video_path, logs
            
        except subprocess.TimeoutExpired:
            raise CompilationError("Compilation timed out")
        except subprocess.CalledProcessError as e:
            raise CompilationError(f"Compilation failed: {e.stderr}")
    
    async def _run_in_docker(
        self, 
        cmd: List[str], 
        code_file: Path
    ) -> Tuple[str, str]:
        """Run manim in isolated Docker container."""
        # Docker command to run manim safely
        docker_cmd = [
            "docker", "run",
            "--rm",
            "--network", "none",  # No network access
            "--memory", "2g",      # Memory limit
            "--cpus", "2",         # CPU limit
            "-v", f"{code_file.parent}:/workspace",
            "manimcommunity/manim:latest",
            *cmd
        ]
        
        try:
            result = subprocess.run(
                docker_cmd,
                capture_output=True,
                text=True,
                timeout=settings.MANIM_TIMEOUT,
                check=True
            )
            
            # Video will be in mounted volume
            video_path = code_file.parent / "output" / "video.mp4"
            if not video_path.exists():
                raise CompilationError("No video file generated")
            
            logs = result.stdout + result.stderr
            return str(video_path), logs
            
        except Exception as e:
            raise CompilationError(f"Docker compilation failed: {str(e)}")
```

### 4. Video Generation Celery Task

```python
# src/tasks/video_generation.py
from celery import Task
from src.core.celery_app import celery_app
from src.services.ai.gemini_service import GeminiService
from src.services.validator.code_validator import CodeValidator
from src.services.manim.compiler import ManimCompiler
from src.services.storage.s3_storage import S3Storage
from src.models.video import Video
from src.models.generation_attempt import GenerationAttempt
from src.core.database import SessionLocal
from src.utils.exceptions import ValidationError, CompilationError, AIGenerationError

class VideoGenerationTask(Task):
    """Custom task class with retry logic."""
    
    autoretry_for = (AIGenerationError, CompilationError)
    max_retries = 3
    default_retry_delay = 60

@celery_app.task(bind=True, base=VideoGenerationTask)
async def generate_video_task(self, video_id: str, prompt: str):
    """
    Celery task to generate video from prompt.
    
    Args:
        video_id: UUID of video record
        prompt: User's prompt
    """
    db = SessionLocal()
    
    try:
        # Get video record
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video {video_id} not found")
        
        # Update status
        video.status = 'processing'
        db.commit()
        
        # Initialize services
        gemini = GeminiService()
        validator = CodeValidator()
        compiler = ManimCompiler()
        storage = S3Storage()
        
        # Generate code with retry logic
        attempt_number = 0
        context = {}
        
        while attempt_number < 3:
            attempt_number += 1
            
            # Generate Manim code
            code = await gemini.generate_manim_code(prompt, context)
            
            # Log attempt
            attempt = GenerationAttempt(
                video_id=video_id,
                attempt_number=attempt_number,
                generated_code=code
            )
            db.add(attempt)
            db.commit()
            
            # Validate code
            is_valid, errors = validator.validate(code)
            
            if not is_valid:
                attempt.validation_error = "; ".join(errors)
                db.commit()
                
                # Prepare context for retry
                context['previous_error'] = "; ".join(errors)
                context['previous_code'] = code
                continue
            
            # Code is valid, try to compile
            try:
                video_path, logs = await compiler.compile(code)
                
                # Upload to storage
                video_url = await storage.upload_video(video_path, video_id)
                
                # Update video record
                video.manim_code = code
                video.video_url = video_url
                video.status = 'completed'
                db.commit()
                
                # Send WebSocket notification
                await notify_completion(video_id, video_url)
                
                return {
                    'status': 'success',
                    'video_id': video_id,
                    'video_url': video_url
                }
                
            except CompilationError as e:
                attempt.validation_error = str(e)
                db.commit()
                
                context['previous_error'] = str(e)
                context['previous_code'] = code
                continue
        
        # All attempts failed
        video.status = 'failed'
        video.error_message = "Failed after 3 attempts"
        db.commit()
        
        await notify_failure(video_id, "Generation failed after multiple attempts")
        
        return {
            'status': 'failed',
            'video_id': video_id,
            'error': 'Max retries exceeded'
        }
        
    except Exception as e:
        # Handle unexpected errors
        video.status = 'failed'
        video.error_message = str(e)
        db.commit()
        
        await notify_failure(video_id, str(e))
        raise
        
    finally:
        db.close()

async def notify_completion(video_id: str, video_url: str):
    """Send WebSocket notification on completion."""
    from src.websocket.server import ws_manager
    await ws_manager.broadcast(
        f"video:{video_id}",
        {
            'type': 'completed',
            'video_id': video_id,
            'video_url': video_url
        }
    )

async def notify_failure(video_id: str, error: str):
    """Send WebSocket notification on failure."""
    from src.websocket.server import ws_manager
    await ws_manager.broadcast(
        f"video:{video_id}",
        {
            'type': 'failed',
            'video_id': video_id,
            'error': error
        }
    )
```

### 5. API Routes

```python
# src/api/v1/videos.py
from flask import Blueprint, request, jsonify
from flask_restx import Namespace, Resource, fields
from src.schemas.video import GenerateVideoRequest, VideoResponse
from src.tasks.video_generation import generate_video_task
from src.models.video import Video
from src.core.database import get_db
from src.utils.exceptions import ValidationError

bp = Blueprint('videos', __name__)
api = Namespace('videos', description='Video generation operations')

# Swagger models
generate_model = api.model('GenerateVideo', {
    'prompt': fields.String(required=True, description='Animation description'),
})

video_model = api.model('Video', {
    'id': fields.String(description='Video ID'),
    'prompt': fields.String(description='Original prompt'),
    'status': fields.String(description='Generation status'),
    'video_url': fields.String(description='Video URL'),
    'created_at': fields.DateTime(description='Creation timestamp'),
})

@api.route('/generate')
class GenerateVideo(Resource):
    @api.expect(generate_model)
    @api.response(202, 'Video generation started')
    @api.response(400, 'Invalid request')
    def post(self):
        """Generate a new video from prompt."""
        data = request.get_json()
        
        # Validate request
        if not data.get('prompt'):
            return {'error': 'Prompt is required'}, 400
        
        # Create video record
        db = next(get_db())
        video = Video(
            prompt=data['prompt'],
            status='pending'
        )
        db.add(video)
        db.commit()
        db.refresh(video)
        
        # Queue generation task
        generate_video_task.delay(str(video.id), data['prompt'])
        
        return {
            'id': str(video.id),
            'status': 'pending',
            'message': 'Video generation started'
        }, 202

@api.route('/<string:video_id>')
class VideoDetail(Resource):
    @api.response(200, 'Success', video_model)
    @api.response(404, 'Video not found')
    def get(self, video_id):
        """Get video details."""
        db = next(get_db())
        video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            return {'error': 'Video not found'}, 404
        
        return {
            'id': str(video.id),
            'prompt': video.prompt,
            'manim_code': video.manim_code,
            'video_url': video.video_url,
            'status': video.status,
            'error_message': video.error_message,
            'created_at': video.created_at.isoformat(),
        }
    
    @api.response(204, 'Video deleted')
    @api.response(404, 'Video not found')
    def delete(self, video_id):
        """Delete a video."""
        db = next(get_db())
        video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            return {'error': 'Video not found'}, 404
        
        # Delete from storage
        if video.video_url:
            storage = S3Storage()
            storage.delete_video(video.video_url)
        
        db.delete(video)
        db.commit()
        
        return '', 204
```

## Configuration

```python
# src/core/config.py
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Manim Video Generator"
    DEBUG: bool = False
    ENV: str = "production"
    
    # Database
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # AI Services
    GEMINI_API_KEY: str
    
    # Manim
    MANIM_OUTPUT_DIR: str = "/tmp/manim_output"
    MANIM_TIMEOUT: int = 300  # 5 minutes
    USE_DOCKER_SANDBOX: bool = True
    
    # Storage
    STORAGE_TYPE: str = "s3"  # 's3' or 'local'
    S3_BUCKET: str = "manim-videos"
    S3_REGION: str = "us-east-1"
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    
    # Security
    SECRET_KEY: str
    ALLOWED_ORIGINS: list = ["http://localhost:3000"]
    
    # Limits
    MAX_PROMPT_LENGTH: int = 1000
    MAX_GENERATION_ATTEMPTS: int = 3
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

## Database Models

```python
# src/models/video.py
from sqlalchemy import Column, String, Text, Integer, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from src.models.base import Base

class Video(Base):
    __tablename__ = "videos"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    prompt = Column(Text, nullable=False)
    manim_code = Column(Text)
    video_url = Column(String(500))
    status = Column(
        Enum('pending', 'processing', 'completed', 'failed', name='video_status'),
        default='pending'
    )
    error_message = Column(Text)
    duration = Column(Integer)  # in seconds
    rating = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

## Testing

```python
# tests/unit/test_validator.py
import pytest
from src.services.validator.code_validator import CodeValidator

def test_valid_manim_code():
    validator = CodeValidator()
    code = """
from manim import *

class TestScene(Scene):
    def construct(self):
        circle = Circle()
        self.play(Create(circle))
        self.wait()
"""
    is_valid, errors = validator.validate(code)
    assert is_valid
    assert len(errors) == 0

def test_dangerous_import():
    validator = CodeValidator()
    code = """
import os
from manim import *

class TestScene(Scene):
    def construct(self):
        os.system('rm -rf /')
"""
    is_valid, errors = validator.validate(code)
    assert not is_valid
    assert any('Dangerous import' in e for e in errors)
```

## Docker Configuration

```dockerfile
# docker/Dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libcairo2-dev \
    libpango1.0-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "src.main:app", "--bind", "0.0.0.0:5000"]
```

## Development Commands

```bash
# Setup virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements/dev.txt

# Run migrations
alembic upgrade head

# Run development server
flask run --debug

# Run Celery worker
celery -A src.core.celery_app worker --loglevel=info

# Run tests
pytest

# Format code
black src/
isort src/

# Type checking
mypy src/
```

## Best Practices

1. **Error Handling**: Always use custom exceptions
2. **Logging**: Structured logging for all operations
3. **Validation**: Validate all inputs thoroughly
4. **Security**: Never trust user code
5. **Performance**: Use async where possible
6. **Testing**: Maintain high test coverage
7. **Documentation**: Keep docstrings updated
8. **Code Quality**: Follow PEP 8, use type hints
