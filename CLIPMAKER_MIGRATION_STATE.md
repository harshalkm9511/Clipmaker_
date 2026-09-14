# Clipmaker Microservices Migration State

## 1. Project Overview

Clipmaker turns uploaded long-form videos into AI-selected short clips. The frontend is Next.js/React/TypeScript. The backend is FastAPI with SQLAlchemy and Alembic, using PostgreSQL in Docker Compose (SQLite is supported locally), Redis, Celery, and a Python ML/media pipeline using Faster-Whisper, PySceneDetect, MediaPipe/OpenCV, and FFmpeg.

## 2. Migration Goal

`Modular Monolith -> Microservices -> Docker -> Kubernetes`

The migration is incremental. Existing functionality and public frontend API contracts must remain compatible while boundaries are extracted one at a time.

## 3. Current Architecture

The frontend still calls the existing FastAPI backend as its gateway. The gateway calls separate Workspace/Asset and Processing Orchestrator services over HTTP, while the Celery worker calls the Media Intelligence service over HTTP. The orchestrator creates and reads processing jobs, then dispatches the unchanged Celery task. Redis, the Celery worker, shared model code, and local storage remain shared; the five owner databases are now separately configured while the legacy shared database is retained as a migration source.

```text
Next.js frontend
        |
        v
FastAPI gateway (/api)
        |
        | HTTP + X-Internal-User-Id
        v
Processing Orchestrator (:8001)
        |                         \
        | Celery dispatch           \ shared PostgreSQL
        v                             \
Redis -> Celery worker -> existing media-processing pipeline
                              |
                              v
                       shared storage_data volume
```

Docker Compose currently defines `db`, `redis`, `backend`, `worker`, `processing-orchestrator`, `workspace-asset`, `media-intelligence`, and `frontend` services.

## 4. Completed Migration Phases

### Phase 1 - Processing Service Boundary

Status: COMPLETE (superseded by Phase 2B)

The original internal `ProcessingService` boundary was created to centralize job creation, dispatch, dispatch-failure handling, and job lookup. Its original file, `backend/app/services/processing.py`, no longer exists because the orchestration logic was moved into the standalone orchestrator in Phase 2B. The focused processing tests remain in `backend/app/testing/test_processing_service.py`.

### Phase 2A - Processing Orchestrator HTTP Service

Status: COMPLETE

Important files: `backend/services/processing-orchestrator/`, `backend/app/services/processing_orchestrator_client.py`, `backend/app/api/videos.py`, and `docker-compose.yml`.

The gateway calls the Processing Orchestrator over HTTP, and Compose defines the service on port 8001. `ProcessingOrchestratorClient` forwards the user identity using `X-Internal-User-Id`. Public routes such as `POST /api/videos/upload` and the job status routes retain their existing frontend-facing shapes.

### Phase 2B - Local Processing Orchestration

Status: COMPLETE

Important files: `backend/services/processing-orchestrator/processing_orchestrator/orchestration.py` and `backend/services/processing-orchestrator/processing_orchestrator/main.py`.

`ProcessingOrchestrator` now owns job lifecycle behavior inside the standalone service. The orchestrator does not import `app.services.processing.ProcessingService`; the existing Celery `process_video_task` and its media pipeline were intentionally left unchanged.

### Phase 2C - Ownership Validation

Status: COMPLETE

Important files: `backend/services/processing-orchestrator/processing_orchestrator/orchestration.py`, `backend/services/processing-orchestrator/processing_orchestrator/main.py`, `backend/app/testing/test_processing_orchestrator.py`, and `backend/app/testing/test_processing_service.py`.

Before creating a job, the orchestrator verifies that the requested `Video` belongs to the gateway user through `Project.user_id`. Unowned or missing videos produce `404 Video not found`, and no `ProcessingJob` is persisted.

## 5. Current Processing Orchestrator

Location: `backend/services/processing-orchestrator/processing_orchestrator/`

Exposed endpoints:

- `GET /health`
- `POST /internal/jobs`
- `GET /internal/jobs/{job_id}`
- `GET /internal/videos/{video_id}/jobs`

The gateway uses `backend/app/services/processing_orchestrator_client.py` and `PROCESSING_ORCHESTRATOR_URL`; Docker Compose configures it as `http://processing-orchestrator:8001` for the gateway container. The gateway forwards `X-Internal-User-Id` and the orchestrator uses it for creation and read ownership checks.

`ProcessingOrchestrator` creates an `uploaded` `ProcessingJob`, persists it, then lazily imports and dispatches the existing `app.workers.tasks.process_video_task`. Dispatch errors mark the job `failed` and store an error message before re-raising.

Temporary dependencies:

- `app.models` and current SQLAlchemy relationships
- `app.core.database.get_db`
- `app.schemas.Job`
- `app.workers.tasks.process_video_task`
- Shared PostgreSQL and `storage_data` volume

These are intentional temporary migration-stage dependencies.

## 6. Current Database Ownership

Current relationships:

```text
User -> Project -> Video -> ProcessingJob -> Clip
Video -> Transcript -> TranscriptSegment -> TranscriptWord
```

Target ownership direction, logically prepared in the application layer:

- Identity Service -> User
- Workspace/Asset Service -> Project, Video
- Processing Orchestrator -> ProcessingJob
- Media Intelligence Service -> Transcript and analysis data
- Rendering/Delivery Service -> Clip and render metadata

Each owner has a separate PostgreSQL target database. The legacy shared PostgreSQL database remains intact for non-destructive backfill and rollback during cutover.

## 7. Target Microservices Architecture

Planned services:

1. Identity Service
2. Workspace/Asset Service
3. Processing Orchestrator
4. Media Intelligence Service
5. Rendering/Delivery Service

```text
Frontend -> Gateway -> Identity / Workspace-Asset / Processing Orchestrator
                                              |
                                      Redis/Celery asynchronous work
                                              |
                              Media Intelligence -> Rendering/Delivery
                                              |
                                         PostgreSQL + storage
```

Use HTTP for synchronous service/API operations and Redis/Celery for asynchronous processing. PostgreSQL may initially stay physically shared while ownership boundaries are established. Do not add Kafka, RabbitMQ, or other infrastructure unless explicitly decided later.

## 8. Important Architecture Rules

- Preserve existing functionality.
- Preserve public frontend API contracts unless explicitly planned.
- Migrate incrementally.
- Do not rewrite unrelated code.
- Do not move the entire media pipeline at once.
- Do not duplicate business logic.
- Do not introduce unnecessary infrastructure.
- Services should eventually own their data and avoid direct cross-service database queries.
- Prefer service APIs, events, and IDs over cross-service SQL joins.
- Keep asynchronous media processing through Celery/Redis.
- Kubernetes is a final project requirement and future deployment target.
- Every migration phase must leave the project runnable.

## 9. Known Temporary Coupling / Technical Debt

- Services still import shared SQLAlchemy model code, but their Compose `DATABASE_URL` values point to owner-specific PostgreSQL databases.
- The orchestrator imports the existing Celery task to dispatch the unchanged pipeline.
- The gateway still writes original uploads to local `STORAGE_PATH`; the worker and orchestrator environment share the current storage setup.
- Current models and foreign keys still span domains (`User`, `Project`, `Video`, `ProcessingJob`, `Clip`, and transcripts).
- Backend pipeline statuses include values such as `uploaded`, `pass_1_candidates`, and `clipping`, while `frontend/src/types/api.ts` defines a partially different status union.
- The current internal identity header is trusted because the orchestrator is not intended to be exposed directly to the frontend.
- The Media Intelligence service is called by the worker using the internal `X-Internal-Caller: processing-worker` header. It temporarily reuses the shared transcript, hook-optimization, scoring, evaluator, configuration, and SQLAlchemy model modules.

## 10. Important Security / Configuration Notes

- Compose currently contains sensitive configuration values. Rotate exposed values and move secrets to environment variables or deployment secrets management; do not copy them into documentation.
- The development CORS configuration is permissive and clip download behavior is not production-grade authorization.
- The internal user-ID header must remain private to the gateway-to-orchestrator network path until a stronger internal authentication mechanism is planned.

## 11. Next Planned Step

The exact next step is to run the non-destructive backfill from the retained shared database into the five migrated targets, then verify service health and cutover once Docker Desktop is available. The service definitions, migration chains, and Compose syntax have been validated, but PostgreSQL connectivity, image build, container startup, `/health`, gateway-to-service DNS connectivity, and Redis/Celery runtime connectivity have not been verified because the host Docker Linux engine was stopped.

Expected files/services involved: `docker-compose.yml`, the Workspace/Asset, Processing Orchestrator, and Media Intelligence Dockerfiles, the `workspace-asset`, `processing-orchestrator`, `media-intelligence`, `backend`, `worker`, `redis`, and `db` Compose services.

Do not change the processing pipeline, database schema, frontend, or introduce new infrastructure during that verification. After runtime verification, assess readiness for the next migration phase without starting another extraction automatically.

## 12. Codex Working Instructions

Before making migration changes:

1. Read this file first.
2. Inspect only the relevant files for the current phase.
3. Do not rediscover the entire repository unless necessary.
4. Make one architectural change at a time.
5. Preserve existing behavior.
6. Run focused tests/checks after changes.
7. Update this file after completing a migration phase.
8. Never claim a phase is complete without verifying the repository.

## 13. Verification History

- The Processing Orchestrator now uses a local `ProcessingJobRepository` boundary for processing-job persistence and ownership queries. It still temporarily depends on the shared SQLAlchemy/PostgreSQL models and database, plus the existing Celery task.
- The Workspace/Asset service has been extracted at `backend/services/workspace-asset/`; the gateway now delegates Project CRUD and Video upload/deletion to it over HTTP while PostgreSQL, shared SQLAlchemy models, and shared storage remain temporary coupling. Public API contracts remain compatible. The existing Celery/media pipeline and Processing Orchestrator remain separate. Workspace/Asset service runtime verification is pending.
- Final extraction verification passed after restoring the gateway `Video` model import required by the existing Clip listing query. The focused Workspace/Asset, client, gateway, and Processing Orchestrator tests pass.
- The Media Intelligence service has been extracted at `backend/services/media-intelligence/`. The worker now calls it through `backend/app/services/media_intelligence_client.py` for transcript storage/retrieval, semantic segmentation, candidate generation, hook optimization, candidate ranking/scoring, and LLM analysis. The service temporarily reuses shared SQLAlchemy-backed implementation modules and PostgreSQL; Clip persistence, rendering, and ProcessingJob orchestration remain in the worker. Media Intelligence service runtime verification is pending.
- Rendering/Delivery internal boundary preparation is complete in `backend/app/services/rendering_delivery.py`. The Celery worker delegates subtitle generation, vertical reframing, FFmpeg clip rendering, and Clip record staging to `RenderingDeliveryService`, while ProcessingJob lifecycle, Celery orchestration, and the final shared-session commit remain in `backend/app/workers/tasks.py`. No Rendering/Delivery microservice has been created; the boundary still temporarily uses shared SQLAlchemy models, database sessions, local storage, and existing media helpers.
- Rendering/Delivery extraction is complete at `backend/services/rendering-delivery/`. Its FastAPI entry point is `rendering_delivery/main.py`, its Dockerfile is `backend/services/rendering-delivery/Dockerfile`, and the worker client is `backend/app/services/rendering_delivery_client.py`. The worker sends one authenticated `POST /internal/rendering/clips` request per selected clip to `rendering-delivery:8004` using `X-Internal-Caller: processing-worker`; the service reuses `RenderingDeliveryService` for subtitles, reframing, FFmpeg rendering, and Clip persistence. ProcessingJob lifecycle, Celery orchestration, and the Media Intelligence HTTP flow remain in the worker. Shared PostgreSQL/SQLAlchemy models, database sessions, local storage, and the existing rendering helpers remain temporary coupling. Focused Rendering/Delivery and processing tests (17 total), Python compilation, and `docker compose config --quiet` passed; Docker image build/runtime verification remains unavailable because the Docker Desktop Linux engine is not running. Remaining migration phases include Identity Service and later database/storage ownership hardening and Kubernetes deployment.
- Gemini API-key configuration no longer contains a hardcoded repository value; Compose now supplies `GEMINI_API_KEY` through environment interpolation. The Gemini application logic is unchanged.
- Historical Identity internal boundary preparation was completed in `backend/app/services/identity.py` before the implementation was extracted. The auth routes delegated registration, authentication, and access-token creation to `IdentityService`, while `deps.py` delegated user lookup after retaining OAuth2 bearer extraction and JWT decoding. The current Identity Service extraction is recorded below as COMPLETE.
- Identity Service extraction is complete at `backend/services/identity/`, with entry point `identity/main.py`, application logic in `identity/service.py`, Dockerfile at `backend/services/identity/Dockerfile`, and gateway client at `backend/app/services/identity_client.py`. The gateway preserves `POST /api/auth/register`, `POST /api/auth/login`, and `GET /api/auth/me` while routing identity operations over authenticated HTTP to `identity:8005`; OAuth2 bearer extraction and JWT validation remain in the gateway. The old monolith IdentityService implementation was removed. The service temporarily shares the `User` model, PostgreSQL, JWT secret/configuration, and security helpers; database ownership separation remains pending. Focused Identity service, client, gateway, and processing tests (10 total) passed, as did imports, compilation, and `docker compose config --quiet`.
- Gateway/API composition hardening is complete. Auth, Project/Video, and processing routes delegate operations to Identity, Workspace/Asset, and Processing Orchestrator clients respectively; Clip listing/download remains temporary gateway-side shared-database composition because the public Job/Clip contract still requires it. Focused gateway/client/service tests (30 total), imports, compilation, and `git diff --check` passed.
- Contract #1 is complete: Workspace/Asset now exposes the internal `GET /internal/videos/{video_id}/processing-context` contract, returning only `video_id` and `file_path` after gateway-user or trusted processing-worker authorization. Processing Orchestrator ownership validation and the Celery worker consume this client boundary instead of directly querying/traversing Workspace `Video`/`Project`; shared PostgreSQL, SQLAlchemy models, foreign keys, and local storage remain temporary coupling. Focused Workspace/Asset, client, Processing Orchestrator, and worker contract tests (27 total), imports, compilation, `git diff --check`, and `docker compose config --quiet` passed.
- Contract #2 is complete: the Processing Orchestrator exposes trusted-worker `GET /internal/worker/jobs/{job_id}` and `PATCH /internal/worker/jobs/{job_id}/status` endpoints using `X-Internal-Caller: processing-worker`. The Celery worker now uses `ProcessingOrchestratorClient` for `ProcessingJob` lookup and status updates instead of direct SQLAlchemy access; shared PostgreSQL, SQLAlchemy models, and the worker-to-orchestrator Celery dispatch remain temporary coupling. Focused Processing Orchestrator, client, repository, and worker contract tests (19 total), imports, compilation, `git diff --check`, and `docker compose config --quiet` passed.
- Cross-service database-boundary preparation is complete: active gateway, worker, Processing, Rendering/Delivery, and Media Intelligence paths no longer perform direct cross-service ORM queries. Rendering retrieves subtitle words from Media Intelligence, Processing retrieves Clip metadata from Rendering for nested Job responses, and Workspace deletion coordinates transcript cleanup through Media Intelligence. Cross-service application references are scalar IDs; same-service ORM relationships remain. Shared PostgreSQL, sessions, service model modules, physical database constraints, local storage, and the existing public composition contracts remain intentionally temporary coupling. The project is ready for the first physical database-separation phase, which must define migration ordering and complete coordinated deletion semantics before removing the shared physical constraints.
- Physical PostgreSQL separation is configured for all five owners without deleting the legacy shared database. Compose defines `db-identity`, `db-workspace`, `db-processing`, `db-media-intelligence`, and `db-rendering`; each service has its own `DATABASE_URL` and owner-only Alembic history under its service directory. `backend/scripts/split_databases.py` provides an explicit, ID-preserving, non-destructive backfill from `SOURCE_DATABASE_URL` into the target URLs. Owner migrations passed isolated SQLite upgrade smoke tests, focused application tests (52), compilation/import checks, `git diff --check`, and `docker compose config --quiet`. Docker runtime and live PostgreSQL/data-copy verification remain pending because the Docker Desktop Linux engine is unavailable.

- Focused processing/orchestrator tests are present in `backend/app/testing/test_processing_service.py` and `backend/app/testing/test_processing_orchestrator.py`. The latest recorded migration check ran 12 focused tests successfully.
- Python compilation and Processing Orchestrator import checks were recorded as successful during the latest migration phase.
- `docker compose config --quiet` was recorded as successful.
- Docker image build, Compose startup, and `/health` reachability are not verified. A prior attempt was blocked because the local Docker Desktop Linux engine was not running.

## 14. Current Project Status (Latest)

This section is authoritative for the current state and supersedes earlier historical notes that recorded Docker/runtime work as pending.

Clipmaker is currently migrating from a modular monolith toward microservices. Kubernetes remains a future project requirement. The current Docker services and ports are:

- `identity`: 8005
- `workspace-asset`: 8002
- `processing-orchestrator`: 8001
- `media-intelligence`: 8003
- `rendering-delivery`: 8004
- `backend` API gateway: 8000
- `frontend`: 3000
- `worker` Celery, `redis`, and PostgreSQL database containers

Physical PostgreSQL separation is implemented and retains the legacy shared `db` as a migration source and rollback reference:

- `db-identity` -> `identity`
- `db-workspace` -> `workspace`
- `db-processing` -> `processing`
- `db-media-intelligence` -> `media_intelligence`
- `db-rendering` -> `rendering`

Service-specific Alembic metadata and migration histories are implemented and validated for the five owner databases.

The active cross-service boundaries are:

- Workspace/Asset processing context: `GET /internal/videos/{video_id}/processing-context`
- Processing job lookup/status: `GET /internal/worker/jobs/{job_id}` and `PATCH /internal/worker/jobs/{job_id}/status`
- Media Intelligence transcript word retrieval and transcript deletion APIs
- Rendering/Delivery clip lookup and job clip APIs

The gateway no longer directly queries `Clip`, `ProcessingJob`, or `Video` for these boundary operations. Processing no longer traverses `ProcessingJob.clips`, and the worker uses service clients instead of direct `ProcessingJob`/`Video` SQLAlchemy access.

Docker Desktop is currently working and the major Compose containers can start. Rendering/Delivery was rebuilt successfully with `mediapipe==0.10.21`; `mediapipe.__version__` verified as `0.10.21` and `hasattr(mp, "solutions")` verified as true. The TensorFlow Lite XNNPACK/Feedback manager message is non-fatal. The prior indentation issue in `backend/app/services/reframing/renderer.py` was corrected.

The worker currently requires these internal URLs:

- `PROCESSING_ORCHESTRATOR_URL=http://processing-orchestrator:8001`
- `WORKSPACE_ASSET_URL=http://workspace-asset:8002`
- `MEDIA_INTELLIGENCE_URL=http://media-intelligence:8003`
- `RENDERING_DELIVERY_URL=http://rendering-delivery:8004`

The backend also requires `RENDERING_DELIVERY_URL`. A malformed Compose environment entry previously caused the backend to omit it; each variable is now a separate YAML list entry.

`GEMINI_API_KEY` is configured for `media-intelligence`. Previous logs still showed `Gemini Error: HTTP Error 404: Not Found` while the analysis endpoint returned HTTP 200, so the Gemini model/API integration remains an open issue. No secret values belong in this handoff.

The rendering call path is:

`POST /internal/rendering/clips` -> `rendering_delivery/main.py` -> `RenderingDeliveryApplication.render_selected_clip` -> `app.services.rendering_delivery.RenderingDeliveryService.render_selected_clip` -> `generate_vertical_crop_filter()`.

Recent rendering requests returned HTTP 200 without `Reframing:` logs; actual reframing execution for those jobs still needs verification if relevant.

The current major reliability issue is long-video transcription. A 2h28m video reached transcription after approximately 39.9 seconds of audio extraction and 378.5 seconds of scene detection, then `ForkPoolWorker-8` exited with SIGKILL and Celery raised `WorkerLostError`. The worker is now configured with `--concurrency=1` as a temporary memory-stability measure.

Confirmed transcription configuration in `backend/app/workers/tasks.py`:

- Faster-Whisper model `base`, CPU device, `int8` compute type
- `beam_size=5`, `word_timestamps=True`
- Audio is extracted to WAV and passed by file path
- VAD is not explicitly enabled
- No application-level bounded chunking exists
- `segments = list(segments_gen)` materializes the complete result
- `backend/app/services/transcription/` does not exist

The long-video test should be repeated after recreating the worker with `--concurrency=1`. If SIGKILL continues, inspect transcription memory usage, replace full generator materialization, implement bounded/chunked transcription, consider incremental persistence, confirm Docker/host OOM evidence, and potentially separate transcription workers.

The long-filename upload failure is COMPLETE. `backend/services/workspace-asset/workspace_asset/service.py::WorkspaceAssetService.create_video_upload` now stores files as `<video_uuid><original_extension>` while preserving the original name in `Video.filename`. Focused Workspace/Asset tests passed (`9/9`), Python compilation passed, `docker compose config --quiet` passed, and `git diff --check` passed.

The previous download 502 was traced to `backend/app/services/rendering_delivery_client.py` converting `URLError` into `RenderingDeliveryError(502)`. The backend Compose environment now includes `RENDERING_DELIVERY_URL`, and Rendering/Delivery connectivity returned HTTP 200 during diagnostics.

## 15. IMMEDIATE NEXT STEP

Recreate the Celery worker with concurrency=1 and run a new 2+ hour video processing test. Monitor worker logs. If the worker is still killed with SIGKILL during faster-whisper transcription, inspect backend/app/workers/tasks.py and the actual transcription implementation before changing anything else. Then implement bounded transcription/incremental persistence.
