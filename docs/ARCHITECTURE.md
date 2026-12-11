# Architecture

## System components
- Next.js web client: authentication screens, organisation dashboard, recording/upload UI, transcript review, rich note editor and library.
- FastAPI application: authentication integration, tenant-aware REST API, validation, permissions and orchestration.
- PostgreSQL: organisations, users, memberships, sermons, audio assets, transcript segments, note versions, scripture references, jobs and audit events.
- Redis + worker: asynchronous transcription, note generation, export rendering and retries.
- Private object storage: source audio and generated exports.
- AI provider adapters: speech-to-text and structured note generation. Provider credentials stay on the server.

## Processing flow
Browser -> signed upload URL -> private object storage -> API creates processing job -> Redis queue -> worker transcribes -> transcript persisted -> note-generation job -> structured note persisted -> review/editor UI.

## Key design decisions
- Multi-tenancy is enforced through organisation_id and membership checks in every repository query. PostgreSQL row-level security is recommended as defence in depth.
- Audio is never stored as a database blob.
- Transcription and generation are asynchronous. API requests return job IDs rather than waiting for long-running AI calls.
- Preserve immutable transcript revisions and generated-note versions. Edits create new versions.
- Each generated note stores model, provider, prompt version, transcript revision and timestamps.
- Use structured JSON output and validate against Pydantic schemas.
- Scripture references are stored as references, not silently expanded into copyrighted Bible translations.

## Initial API surface
- POST /api/v1/organisations
- POST /api/v1/organisations/{id}/members/invitations
- POST /api/v1/sermons
- GET /api/v1/sermons
- GET /api/v1/sermons/{id}
- POST /api/v1/sermons/{id}/audio-upload-url
- POST /api/v1/sermons/{id}/transcription-jobs
- GET /api/v1/jobs/{id}
- GET /api/v1/sermons/{id}/transcript
- POST /api/v1/sermons/{id}/note-generation-jobs
- GET /api/v1/sermons/{id}/notes
- PATCH /api/v1/sermons/{id}/notes/{version_id}
- POST /api/v1/sermons/{id}/submit-for-review
- POST /api/v1/sermons/{id}/approve
- GET /api/v1/search
- POST /api/v1/sermons/{id}/exports

## Production security checklist
- OIDC/OAuth authentication, secure session cookies and MFA for administrators.
- RBAC plus organisation membership checks.
- Signed, expiring object-storage URLs.
- File signature validation, malware scanning and rate limits.
- Audit log for reads of sensitive assets and all publishing actions.
- Secrets manager, key rotation, backups and tested restore procedures.
- Consent and retention policy for recordings, especially when sermons include personal testimonies or pastoral disclosures.
