# Manim Video Generator - Getting Started

Welcome! This is a minimal working version of the Manim Video Generator.

## What's Included

✅ **Backend (Flask)**
- Gemini AI integration for code generation
- Code validator (AST-based security)
- Manim compiler and renderer
- REST API endpoints

✅ **Frontend (Next.js)**
- Beautiful UI with Tailwind CSS
- Prompt input interface
- Real-time video player
- Download functionality

## Prerequisites

- Python 3.11+
- Node.js 20+
- pnpm
- Google Gemini API key (free tier available at https://makersuite.google.com/app/apikey)

## Quick Start (5 minutes)

### 1. Get Your API Key

1. Go to https://makersuite.google.com/app/apikey
2. Create a new API key (free)
3. Copy the key

### 2. Configure Backend

```bash
cd apps/api

# Create .env file
cp .env.example .env

# Edit .env and add your key:
# GEMINI_API_KEY=your_api_key_here
nano .env
```

### 3. Install Dependencies

```bash
# Backend (from apps/api)
pip install -r requirements.txt

# Frontend (from apps/web)
pnpm install
```

### 4. Run Services (in separate terminals)

**Terminal 1 - Backend:**
```bash
cd apps/api
python src/main.py
```

**Terminal 2 - Frontend:**
```bash
cd apps/web
pnpm dev
```

### 5. Open Browser

Go to: `http://localhost:3000`

## How It Works

1. **Enter Prompt** → Type an animation description (e.g., "Create a blue circle")
2. **Send Request** → Click "Generate Video"
3. **Backend Process:**
   - Gemini AI generates Manim Python code
   - Code validator checks for safety
   - Manim compiler renders video
4. **Watch Result** → Video plays in browser
5. **Download** → Save MP4 to your computer

## Example Prompts

Try these to test the system:

- "Create a blue circle that fades in"
- "Show a sine wave oscillating"
- "Make a square transform into a circle"
- "Write the text 'Hello World' in the center"
- "Visualize a 3x4x5 right triangle"

## File Structure

```
apps/
├── api/                           # Flask backend
│   ├── src/
│   │   ├── main.py               # Flask app entry point
│   │   ├── api/v1/videos.py      # API endpoints
│   │   ├── services/
│   │   │   ├── ai/               # Gemini integration
│   │   │   ├── validator/        # Code validation
│   │   │   └── manim/            # Video rendering
│   │   ├── core/config.py        # Configuration
│   │   └── utils/exceptions.py   # Error handling
│   ├── requirements.txt           # Python dependencies
│   ├── .env.example              # Environment template
│   └── README.md                 # Backend docs
│
└── web/                          # Next.js frontend
    ├── app/
    │   ├── page.tsx              # Home page
    │   ├── generate/
    │   │   └── page.tsx          # Generator interface
    │   └── layout.tsx            # Root layout
    ├── components/ui/            # UI components
    ├── lib/                      # Utilities
    ├── .env.local                # Frontend config
    └── README.md                 # Frontend docs
```

## Architecture Overview

```
Frontend (Next.js)                Backend (Flask)
┌──────────────────┐             ┌──────────────────┐
│  UI Components   │─HTTP/JSON──▶│  Video Endpoint  │
│                  │             │  /videos/generate│
│  - Input Form    │             │                  │
│  - Video Player  │◀─JSON/Video─│  [AI Service]    │
│  - Download Btn  │             │  [Validator]     │
│                  │             │  [Compiler]      │
└──────────────────┘             └──────────────────┘
                                         │
                                    Gemini API
                                         │
                                    Manim Engine
```

## API Endpoints

### Generate Video

```
POST http://localhost:5000/api/v1/videos/generate

Request:
{
  "prompt": "Create a rotating cube"
}

Response:
{
  "id": "abc123",
  "video_url": "/api/v1/videos/abc123/download",
  "status": "completed"
}
```

### Download Video

```
GET http://localhost:5000/api/v1/videos/{video_id}/download
```

### Health Check

```
GET http://localhost:5000/api/v1/health
```

## Troubleshooting

### "GEMINI_API_KEY not set"
- Edit `apps/api/.env` and add your actual API key
- Restart the backend server

### "Failed to generate video" / "Video not found"
- Check backend logs for detailed error messages
- Ensure your Gemini API key is valid
- Try a simpler prompt first

### "Cannot connect to localhost:5000"
- Make sure backend is running: `python src/main.py`
- Check it's listening on port 5000
- Verify no firewall is blocking the connection

### "Module not found" errors in Python
- Ensure you're using the virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### "npm/pnpm not found"
- Install pnpm: `npm install -g pnpm`
- Or use npm directly: `npm install` then `npm run dev`

## Performance Notes

- **First generation:** 10-40 seconds (includes API calls + rendering)
- **Subsequent requests:** Similar time (not cached yet)
- **Complexity:** More complex animations take longer to render
- **Quality:** Using "low quality" for fast testing (can be changed in compiler.py)

## Next Steps

After verifying the basic flow works:

1. **Add Database** - Store video history
2. **User Authentication** - Save user's videos
3. **Async Processing** - Use Celery for background jobs
4. **WebSocket Updates** - Real-time progress tracking
5. **Advanced UI** - Gallery, templates, editing
6. **Deployment** - Docker, cloud hosting (AWS/Google Cloud)

## Documentation

- [Backend Guide](./apps/api/README.md) - Architecture, services, API
- [Frontend Guide](./apps/web/README.md) - Components, features, styling
- [Architecture](./docs/ARCHITECTURE.md) - System design overview
- [Setup Guide](./docs/SETUP.md) - Detailed installation steps

## Support

Need help?
1. Check the README files in apps/api and apps/web
2. Review the troubleshooting section above
3. Check the error messages in browser console and server logs
4. Verify all prerequisites are installed correctly

## License

MIT License - See LICENSE file for details

---

**Happy animating! 🎬**
