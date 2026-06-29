# AI Video Clipping Platform

An industry-level, SaaS-ready platform that uses AI to automatically extract meaningful short clips from long videos based on emotions and keywords.

## Architecture
- **Frontend**: Next.js 14 (App Router) + Tailwind CSS
- **Backend API**: FastAPI (Python)
- **Background Workers**: Celery
- **Message Broker**: Redis
- **Database**: PostgreSQL (or SQLite for local dev)
- **ML Pipeline**: PySceneDetect, Faster-Whisper, MoviePy

## Quick Start (Docker)

1. Make sure you have Docker and Docker Compose installed.
2. Clone/download the project.
3. Run the complete stack:
   ```bash
   docker-compose up --build
   ```
4. Access the applications:
   - Frontend: `http://localhost:3000`
   - Backend API Docs: `http://localhost:8000/docs`

During local development, frontend source files are mounted into the container and watched with polling so UI changes appear after saving. If you change dependencies or Docker config, run `docker-compose up --build`; for normal UI/code edits, `docker-compose up` is enough.

## Local Development (Without Docker)

To run without Docker (useful if you need direct access to host GPU for Whisper):

1. **Start Redis & Postgres (Optional)**
   ```bash
   docker-compose up redis db -d
   ```

2. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
                   or 
   python -m uvicorn app.main:app --reload --port 8000
   ```

3. **Celery Worker**
   Open a new terminal:
   ```bash
   cd backend
   celery -A app.workers.tasks worker --loglevel=info --pool=solo
   ```
   *(Note: On Windows, Celery often requires `--pool=solo` to work properly).*

4. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

<!-- The platform is built to be modular, so the basic rule-based classifier in `app/workers/tasks.py` can be easily swapped out for an LLM (like Google Gemini) when you are ready to scale the AI capabilities. -->


