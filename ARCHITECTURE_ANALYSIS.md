# Clipmaker Architecture Analysis

This document records the read-only architecture audit of the existing Clipmaker project and proposes an incremental migration path toward microservices.

No source code or configuration changes are included in this analysis.

## 1. Current Architecture

The project is currently a modular monolith, not an existing microservices system.

```text
Next.js frontend
        |
        | HTTP + Bearer JWT
        v
FastAPI monolith
        |
        +-- PostgreSQL or SQLite
        +-- Local shared filesystem volume
        +-- Redis
        +-- Celery worker
                 |
                 +-- Whisper transcription
                 +-- Scene detection
                 +-- Candidate generation
                 +-- Hook optimization
                 +-- AI analysis
                 +-- Scoring and ranking
                 +-- Subtitle generation
                 +-- Face detection/reframing
                 +-- FFmpeg rendering
```

### Frontend

The frontend is a Next.js App Router application using React, TypeScript, Tailwind CSS, TanStack Query, Axios, React Hook Form, Zod, Zustand, and Framer Motion.

Relevant files:

- `frontend/src/lib/api.ts`
- `frontend/src/types/api.ts`
- `frontend/src/app/context/AuthContext.tsx`
- `frontend/src/app/(auth)/login/page.tsx`
- `frontend/src/app/(auth)/signup/page.tsx`
- `frontend/src/app/(dashboard)/upload/page.tsx`
- `frontend/src/app/(dashboard)/projects/[id]/page.tsx`
- `frontend/src/app/(dashboard)/projects/[id]/processing/page.tsx`
- `frontend/src/app/(dashboard)/projects/[id]/results/page.tsx`
- `frontend/src/app/(dashboard)/projects/[id]/editor/page.tsx`

The frontend calls one API base URL and sends the JWT in the `Authorization` header. Processing status is polled every three seconds until completion or failure.

### Backend

The backend is a FastAPI application mounted under `/api`.

Relevant files:

- `backend/app/main.py`
- `backend/app/api/__init__.py`
- `backend/app/api/auth.py`
- `backend/app/api/projects.py`
- `backend/app/api/videos.py`
- `backend/app/api/deps.py`

### API routes

Authentication:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`

Projects:

- `POST /api/projects/`
- `GET /api/projects/`
- `GET /api/projects/{project_id}`

Videos and processing:

- `POST /api/videos/upload`
- `GET /api/videos/jobs/{job_id}`
- `GET /api/videos/{video_id}/jobs`
- `DELETE /api/videos/{video_id}`
- `GET /api/videos/clips`
- `GET /api/videos/download/{clip_id}`

There are currently no public transcript, transcript search, clip update, clip editing, password reset, billing, or project deletion routes.

## 2. Data Models and Database Access

All database entities are defined in one SQLAlchemy model module:

`backend/app/models/__init__.py`

Current entities:

- `User`
- `Project`
- `Video`
- `ProcessingJob`
- `Clip`
- `Transcript`
- `TranscriptSegment`
- `TranscriptWord`

All entities use the same database connection and ORM session. Alembic migrations are located in:

- `backend/alembic/versions/43edc81a3ec2_initial_schema.py`
- `backend/alembic/versions/687202eba4dd_add_transcript_models.py`

The project supports PostgreSQL through Docker and SQLite for local development. Database setup is implemented in:

- `backend/app/core/database.py`
- `backend/app/core/config.py`

Current cross-domain relationships are implemented using direct SQL foreign keys and ORM relationships. API queries also join across users, projects, videos, jobs, and clips in the same database.

## 3. Authentication

Authentication is implemented inside the FastAPI monolith:

- Passwords are hashed with Passlib and bcrypt.
- Login returns a JWT access token.
- The JWT contains the user ID in the `sub` claim.
- Protected routes decode the JWT and query the `users` table.
- The frontend stores the token in browser `localStorage`.

Relevant files:

- `backend/app/api/auth.py`
- `backend/app/api/deps.py`
- `backend/app/core/security.py`
- `frontend/src/lib/api.ts`
- `frontend/src/app/context/AuthContext.tsx`

The current system uses a shared symmetric secret. Extracted services will need a consistent JWT validation strategy.

## 4. Video, Clip, and AI Processing

The upload flow is currently:

1. The frontend creates a project.
2. The frontend uploads a video as multipart form data.
3. The API validates project ownership.
4. The API creates a `Video` row.
5. The API writes the uploaded file to `STORAGE_PATH`.
6. The API creates a `ProcessingJob` row.
7. The API calls `process_video_task.delay(job.id)`.

The complete processing pipeline is implemented in:

`backend/app/workers/tasks.py`

The active pipeline performs:

1. Audio extraction through FFmpeg.
2. Video duration detection.
3. Scene detection with PySceneDetect.
4. Speech transcription with Faster-Whisper.
5. Transcript persistence.
6. Semantic transcript segmentation.
7. Candidate segment generation.
8. Hook optimization using transcript words.
9. Deterministic multi-signal scoring.
10. Candidate ranking and redundancy reduction.
11. Gemini-based category, score, and reason generation.
12. Subtitle generation in ASS format.
13. Face detection with MediaPipe and OpenCV.
14. Vertical crop/reframing calculation.
15. Final clip rendering through FFmpeg.
16. Clip persistence in the database.
17. Pipeline report generation.

Relevant modules:

- `backend/app/media`
- `backend/app/services/transcripts`
- `backend/app/services/hook_optimization`
- `backend/app/services/scoring`
- `backend/app/services/subtitles`
- `backend/app/services/reframing`
- `backend/app/utils/pipeline_logger.py`
- `backend/app/utils/refinement.py`

## 5. Background Jobs and Redis/Celery

Celery is configured in:

`backend/app/workers/tasks.py`

Redis is used as both:

- Celery broker
- Celery result backend

The Docker Compose setup runs one API container and one worker container from the same backend image. Both containers mount the same source code and the same `storage_data` volume.

Only one main Celery task currently owns the full processing pipeline: `process_video_task(job_id)`.

This is an important coupling point. A failure late in rendering causes the whole task to fail, even when earlier transcription and analysis stages succeeded.

## 6. File Storage

The current storage system is a local filesystem directory configured with `STORAGE_PATH`.

The API writes original uploads to the shared directory. The worker reads those files and writes audio files, subtitle files, rendered clips, and diagnostic reports to the same directory.

Docker Compose uses:

- `postgres_data` for PostgreSQL
- `storage_data` for media files

The current system stores filesystem paths in database columns such as `Video.file_path` and `Clip.file_path`.

This works locally because the API and worker share a volume. It will become fragile when services run independently.

## 7. Environment and Docker Configuration

Relevant files:

- `.env.example`
- `docker-compose.yml`
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `backend/app/core/config.py`

Docker Compose currently defines:

- PostgreSQL 15
- Redis 7
- FastAPI backend
- Celery worker
- Next.js frontend

The backend Dockerfile installs FFmpeg and Python dependencies including Celery, Redis, Faster-Whisper, PySceneDetect, MediaPipe, OpenCV-related dependencies, JWT, bcrypt, and AI client libraries.

The frontend Dockerfile supports a multi-stage Next.js build.

Important configuration concerns:

- `docker-compose.yml` contains a hardcoded Gemini API key. This key should be treated as compromised and rotated.
- CORS allows all origins with credentials enabled.
- A development JWT secret is used as a fallback.
- Environment defaults differ between `config.py`, `database.py`, `.env.example`, and Compose.
- The frontend uses `backend` for server-side Docker requests and `localhost` for browser requests.

## 8. Actual Business Domains

The real business domains currently present are:

1. Identity and authentication
2. Project and workspace management
3. Video asset ingestion and storage
4. Processing job orchestration
5. Speech transcription
6. Candidate and hook intelligence
7. Clip scoring and ranking
8. Subtitle generation
9. Automatic vertical reframing
10. Clip rendering and delivery
11. Operational logging and diagnostics

Some frontend domains are currently placeholders rather than implemented backend capabilities:

- Billing
- Password reset
- Subscription plans
- Usage credits
- Clip editing
- Clip updates
- Project deletion
- Transcript search API

## 9. Proposed Microservices Architecture

The practical target architecture should use five independently deployable business services while retaining a stable API gateway or backend-for-frontend.

```text
Frontend
   |
   v
API Gateway / Backend-for-Frontend
   |
   +--> Identity Service
   +--> Workspace and Asset Service
   +--> Processing Orchestrator
   +--> Media Intelligence Service
   +--> Rendering and Delivery Service

Redis/Celery remains the asynchronous execution mechanism.
PostgreSQL may initially remain one physical database with logical ownership boundaries.
Storage is accessed through asset IDs and storage keys rather than shared filesystem paths.
```

The existing FastAPI application should initially act as the gateway. It does not need to become an independent service immediately.

## 10. Service Responsibilities

### Identity Service

Responsibility:

- Registration
- Login
- Password hashing and verification
- JWT issuance
- Current-user lookup
- Authentication validation

Existing functionality:

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `User` model
- JWT and bcrypt helpers

Data owned:

- User ID
- Email
- Password hash
- Account creation time
- Future subscription and credit data

APIs exposed:

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- Internal user/token validation if required

Communication:

- HTTP for login and user lookup
- Local JWT validation using a shared signing key or public key where possible

Dependencies:

- Database
- Secret configuration

### Workspace and Asset Service

Responsibility:

- Projects
- Project ownership
- Uploaded video metadata
- Upload intake
- Asset lifecycle
- Video deletion

Existing functionality:

- Project creation and listing
- Project ownership checks
- Video metadata creation
- Upload file writing
- Video deletion

Data owned:

- Projects
- Project ownership
- Video IDs
- Original filenames
- Upload timestamps
- Media metadata
- Storage object IDs
- Upload state

APIs exposed:

- `POST /projects`
- `GET /projects`
- `GET /projects/{id}`
- `POST /videos`
- `GET /videos/{id}`
- `DELETE /videos/{id}`
- Upload completion endpoint

Dependencies:

- Identity Service
- Storage
- Processing Orchestrator

Communication:

- HTTP for project and asset queries
- Asynchronous `VideoUploaded` event after upload completion

### Processing Orchestrator

Responsibility:

- Job creation
- Pipeline coordination
- Job status
- Stage transitions
- Retry handling
- Failure handling
- Completion events

Existing functionality:

- `ProcessingJob` model
- Status transitions
- Celery task dispatch
- Job status polling
- Error recording

Data owned:

- Job ID
- Video ID
- Custom instruction
- Current status
- Error message
- Stage timestamps
- Retry count
- Pipeline version

APIs exposed:

- `POST /jobs`
- `GET /jobs/{id}`
- `GET /videos/{video_id}/jobs`
- Internal stage-completion operations

Communication:

- Asynchronous Redis/Celery messages for long-running work
- HTTP for status reads and retry operations

Dependencies:

- Workspace and Asset Service
- Media Intelligence Service
- Rendering and Delivery Service
- Redis/Celery

### Media Intelligence Service

Responsibility:

- Audio preparation for transcription
- Whisper transcription
- Transcript persistence
- Transcript segmentation
- Scene detection
- Candidate generation
- Hook optimization
- AI categorization
- Deterministic scoring
- Candidate ranking

Existing functionality:

- Faster-Whisper transcription
- Transcript, segment, and word storage
- Semantic segmentation
- Candidate generation
- Hook optimization
- Gemini analysis
- Scoring and ranking modules

Data owned:

- Transcripts
- Transcript segments
- Transcript words
- Scene boundaries
- Candidate moments
- Scores
- Analysis reasons
- Model and pipeline version metadata

APIs exposed:

- Internal transcription command
- `GET /videos/{video_id}/transcript`
- `GET /videos/{video_id}/transcript/search`
- Internal analysis and ranking operations

Communication:

- Asynchronous for transcription and analysis
- HTTP for transcript retrieval and search

Dependencies:

- Storage
- Whisper model
- FFmpeg
- Gemini API when configured
- Database

### Rendering and Delivery Service

Responsibility:

- Subtitle generation
- Face detection and tracking
- Vertical crop calculation
- FFmpeg rendering
- Clip persistence
- Download and streaming URLs

Existing functionality:

- ASS subtitle generation
- Caption chunking and styling
- MediaPipe face detection
- Reframing and crop expression generation
- FFmpeg rendering
- Clip records
- Clip download route

Data owned:

- Clip records
- Start and end times
- Categories and scores
- Render status
- Output asset IDs
- Subtitle and rendering options
- Failure reasons

APIs exposed:

- Internal render command
- `GET /clips`
- `GET /clips/{id}`
- `GET /clips/{id}/download`
- Future `PATCH /clips/{id}` for editor changes

Communication:

- Asynchronous for rendering
- HTTP or signed download URLs for delivery

Dependencies:

- Storage
- FFmpeg
- MediaPipe/OpenCV
- Transcript data
- Processing Orchestrator

## 11. Service-to-Service Communication Flow

Target flow:

```text
1. Frontend uploads through the gateway.
2. Workspace service creates project, video, and asset metadata.
3. Workspace service publishes VideoUploaded.
4. Processing Orchestrator creates a processing job.
5. Orchestrator queues transcription and scene analysis.
6. Intelligence service stores transcript and candidate results.
7. Orchestrator queues rendering for selected candidates.
8. Rendering service creates clip assets.
9. ClipReady events update the job projection.
10. Frontend polls the gateway for job and clip status.
```

Use HTTP for:

- Authentication
- Project queries
- Asset metadata
- Job status
- Transcript reads
- Clip listing
- Download URL requests

Use asynchronous Redis/Celery messages for:

- Video processing
- Transcription
- AI calls
- Candidate generation
- Rendering
- Retries
- Completion and failure notifications

Redis and Celery are already present and are justified by the workload. Kafka or another event platform is not currently necessary.

## 12. Database and Data Ownership Plan

### Current ownership

All domains currently share one database, one SQLAlchemy model module, and one Alembic migration stream.

### Target ownership

Identity Service:

- `users`

Workspace and Asset Service:

- `projects`
- `videos`

Processing Orchestrator:

- `processing_jobs`

Media Intelligence Service:

- `transcripts`
- `transcript_segments`
- `transcript_words`
- Future candidate and analysis tables

Rendering and Delivery Service:

- `clips`
- Render output metadata

During the early migration stages, all services may use the same PostgreSQL instance with separate schemas or database users. Separate physical databases are not required initially.

Important ownership rules:

- Services must stop querying each other's tables directly.
- Cross-service references should be IDs only.
- Cross-service relationships should be validated through APIs or events.
- Foreign keys should not span service ownership boundaries.

For example, `processing_jobs.video_id` may remain a string reference, but it should eventually stop being a database-level foreign key into the Workspace Service database.

### Storage ownership

The local filesystem can remain during the first migration stage. However, the public contract should change from absolute filesystem paths to:

- Stable asset IDs
- Storage keys
- Asset metadata
- Temporary download or upload operations

## 13. Functionality That Should Remain Outside the Microservices

These should remain platform or infrastructure concerns:

- Next.js frontend
- API gateway or backend-for-frontend
- CORS configuration
- Frontend route protection
- Shared request and response DTOs
- Health checks
- Logging and tracing conventions
- Docker Compose orchestration
- Kubernetes deployment configuration
- Database migration execution
- Redis/Celery infrastructure
- Environment-variable management
- Storage abstraction

The frontend should continue calling one stable gateway API instead of calling every internal service directly.

## 14. Migration Order

### Phase 1: Establish safe monolith boundaries

- Define stable API contracts.
- Separate route logic from domain logic.
- Introduce stable job and asset identifiers.
- Centralize configuration.
- Normalize job status values.
- Keep current API routes working.

### Phase 2: Extract Identity

Move registration, login, password hashing, JWT handling, and current-user validation. Keep `/api/auth/*` available through the gateway.

### Phase 3: Extract Workspace and Assets

Move projects, videos, ownership validation, upload metadata, and deletion. Preserve the existing project and upload routes through the gateway.

### Phase 4: Extract Processing Orchestration

Move job creation, status tracking, Celery dispatch, retry handling, and failure handling. Initially keep the existing pipeline implementation unchanged behind the new orchestrator.

### Phase 5: Extract Media Intelligence

Move transcript persistence, Whisper transcription, scene detection, candidate generation, hook optimization, scoring, ranking, and Gemini analysis.

### Phase 6: Extract Rendering and Delivery

Move subtitle generation, reframing, FFmpeg rendering, clip persistence, and download behavior.

### Phase 7: Update the Frontend Contract

Replace assumptions about nested ORM responses with explicit API DTOs. Align frontend types with backend responses and implement currently mocked operations when the corresponding service APIs exist.

## 15. Files and Modules That Will Eventually Move or Change

### Identity

- `backend/app/api/auth.py`
- `backend/app/api/deps.py`
- `backend/app/core/security.py`
- `User` model in `backend/app/models/__init__.py`

### Workspace and assets

- `backend/app/api/projects.py`
- Upload and deletion logic in `backend/app/api/videos.py`
- `Project` and `Video` models
- Frontend project hooks and upload page

### Processing

- `backend/app/workers/tasks.py`
- Job status routes
- `ProcessingJob` model
- `frontend/src/hooks/useProcessingStatus.ts`

### Intelligence

- `backend/app/services/transcripts`
- `backend/app/services/hook_optimization`
- `backend/app/services/scoring`
- Whisper and Gemini sections of `backend/app/workers/tasks.py`
- Transcript models and migrations

### Rendering

- `backend/app/services/subtitles`
- `backend/app/services/reframing`
- `backend/app/media`
- Clip creation and download routes
- Clip-related frontend components

### Infrastructure

- `docker-compose.yml`
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `backend/app/core/config.py`
- `backend/alembic/env.py`
- Alembic migration files

## 16. Risks and Compatibility Concerns

### Shared database coupling

The worker, routes, subtitle generator, hook optimizer, and API directly access shared SQLAlchemy models. These joins must eventually become API calls, events, or denormalized read models.

### Shared filesystem coupling

The API and worker currently depend on a shared Docker volume. Independent services will not automatically see the same files.

### Authentication coupling

Every protected route currently validates JWTs and then queries the local `User` table. Extracted services need a consistent validation strategy.

### Long-running task failures

The single Celery task owns the entire pipeline. Stage-level extraction will require idempotency, retries, intermediate state, and clear event contracts.

### Inconsistent status contracts

Backend statuses include values such as `pass_1_candidates`, `pass_2_scoring`, `pass_3_refinement`, and `clipping`. Frontend types expect different values such as `queued`, `analyzing_emotions`, `scoring_moments`, and `generating_clips`. This must be normalized before extraction.

### Incomplete functionality

The following are not complete backend capabilities:

- Clip updates
- Project deletion
- Password reset
- Billing
- Subscription enforcement
- Usage credits
- Transcript API
- Transcript search API

### Security concerns

- A Gemini API key is hardcoded in `docker-compose.yml`.
- CORS allows all origins with credentials enabled.
- A development JWT secret is used as a fallback.
- Clip downloads are unauthenticated.
- Filesystem paths are exposed through database-backed API responses.
- User-provided filenames are used in storage paths.

### Duplicate and unused code

`backend/app/api/videos_download.py` appears incomplete and is not registered by the API router. The working download route is duplicated in `videos.py`.

`backend/app/services/evaluator.py` contains LLM evaluation logic that is not part of the active worker flow.

## 17. Recommended First Implementation Step

The first implementation step should be a non-breaking internal boundary around processing:

> Create a `ProcessingService` interface inside the existing backend that owns job creation, status transitions, and Celery dispatch, while leaving the current pipeline implementation unchanged.

This is the safest first boundary because it:

- Does not require moving the database.
- Preserves the existing frontend routes.
- Isolates the largest coupling point, `process_video_task`.
- Creates a stable contract for later HTTP communication.
- Allows job status and event behavior to be tested before adding independent containers.

After that boundary is stable, the Processing Orchestrator should be the first independently deployed service, followed by Media Intelligence and Rendering.

