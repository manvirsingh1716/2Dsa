"""
README for Backend API
"""

# Manim Video Generator - Backend API

## Overview

Flask-based Python API that:
1. Accepts natural language prompts from frontend
2. Generates Manim code using Google Gemini AI
3. Validates the generated code using AST parsing
4. Compiles and renders videos using Manim
5. Returns video files for download

## Quick Start

### 1. Install Dependencies

```bash
cd apps/api
pip install -r requirements.txt
```

### 2. Setup Environment

Copy the .env file and add your Gemini API key:

```bash
cp .env.example .env
# Edit .env and add: GEMINI_API_KEY=your_key_here
```

### 3. Run the Backend

```bash
cd apps/api
python src/main.py
```

Server will run at `http://localhost:5000`

## API Endpoints

### Generate Video

```
POST /api/v1/videos/generate

Request:
{
  "prompt": "Create a blue circle that transforms into a red square"
}

Response:
{
  "id": "abc123",
  "video_url": "/api/v1/videos/abc123/download",
  "status": "completed",
  "message": "Video generated successfully"
}
```

### Download Video

```
GET /api/v1/videos/{video_id}/download
```

Returns the MP4 video file.

### View Video (Stream)

```
GET /api/v1/videos/{video_id}/view
```

Streams the video in browser.

### Health Check

```
GET /api/v1/health
```

Returns API status.

## Architecture

### Services

1. **GeminiService** - Generates Manim code from prompts
   - Uses Google Generative AI (Gemini)
   - Implements prompt engineering best practices
   - Handles response parsing and code extraction

2. **CodeValidator** - Validates generated code
   - AST-based analysis for syntax and structure
   - Security checks to prevent dangerous operations
   - Ensures Manim code follows conventions

3. **ManimCompiler** - Compiles and renders videos
   - Executes Manim code in isolated environment
   - Manages temporary directories and files
   - Handles error reporting and logging

### Request Flow

```
User Prompt
    ↓
[Flask API receives POST request]
    ↓
[GeminiService generates Manim code]
    ↓
[CodeValidator checks code safety]
    ↓
[ManimCompiler renders video]
    ↓
[Return video URL to frontend]
```

## Code Organization

- `src/main.py` - Flask application setup and routes
- `src/api/v1/videos.py` - Video generation endpoints
- `src/services/ai/gemini_service.py` - AI code generation
- `src/services/validator/code_validator.py` - Code validation
- `src/services/manim/compiler.py` - Video rendering
- `src/core/config.py` - Configuration management
- `src/utils/exceptions.py` - Custom exceptions

## Logging & Debugging

The API logs all generation requests with unique IDs:

```
[abc123] Generating Manim code from prompt: ...
[abc123] Generated code: ...
[abc123] Validating generated code
[abc123] Code validation passed
[abc123] Compiling Manim code to video
[abc123] Video compiled: /path/to/video.mp4
```

## Error Handling

Errors are caught and returned as JSON:

```json
{
  "error": "Generated code validation failed",
  "details": "No Scene class found; Must inherit from Scene."
}
```

## Performance

- Gemini API call: ~2-5 seconds
- Code validation: <100ms
- Manim rendering: 5-30 seconds (depending on complexity)
- Total: 10-40 seconds per generation

## Future Improvements

- Rate limiting
- User authentication
- Database storage of videos
- Asynchronous processing with Celery
- WebSocket updates for progress tracking
- Retry logic with self-correction
