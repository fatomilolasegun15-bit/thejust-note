# TheJust Note

Open-source sermon transcription, note generation and church sermon management for pastors, churches and ministry organisations.

TheJust Note is designed for self-hosting. Each church has its own workspace, members and sermon library. Churches choose their AI provider and remain in control of their sermon data.

> **Development status:** Early MVP. This repository is not yet production-ready. Review the security and deployment checklist before using real church recordings or personal data.

## What is included

- Next.js App Router frontend with TypeScript.
- TipTap sermon note editor.
- FastAPI backend with SQLAlchemy 2 and Pydantic.
- PostgreSQL database and Alembic migration foundation.
- Organisation workspaces and membership roles.
- JWT authentication and Argon2 password hashing.
- Organisation-scoped sermon and note API routes.
- PostgreSQL Row-Level Security policies.
- Initial OpenAI-powered structured sermon-note generation.
- Docker Compose development environment.

## Planned work

- Browser-based live audio recording.
- Secure audio upload and private object storage.
- Background transcription and note-generation jobs.
- Local AI and local speech-to-text adapters.
- Invitation flows, email verification and MFA.
- Refresh-token rotation and revocation.
- Comprehensive PostgreSQL tenant-isolation tests.
- PDF and DOCX export.
- Production monitoring, backups and deployment guides.

## Technology

| Area | Technology |
|---|---|
| Web application | Next.js, React, TypeScript |
| Note editor | TipTap |
| API | FastAPI, Python |
| ORM and migrations | SQLAlchemy 2, Alembic |
| Database | PostgreSQL 16 |
| Authentication | JWT, Argon2 |
| AI | OpenAI API adapter, with local-provider support planned |
| Background processing | Redis and Celery, integration planned |
| Audio storage | Private S3-compatible storage, integration planned |

## Quick start

Requirements: Docker Desktop or Docker Engine with the Compose plugin.

1. Clone this repository: `git clone https://github.com/YOUR-GITHUB-USERNAME/thejust-note.git`
2. Copy `.env.example` to `.env`.
3. Set a unique `JWT_SECRET` and, if using OpenAI generation, an `OPENAI_API_KEY`.
4. Ensure the PostgreSQL password in `.env`'s `DATABASE_URL` matches the password in `docker-compose.yml`.
5. Start the services:

```bash
docker compose up --build
```

6. Open the application at `http://localhost:3000`.
7. Open the API documentation at `http://localhost:8000/docs`.

Never commit `.env`, API keys, database passwords, sermon recordings or private transcripts.

## Multi-tenant security model

Each church is an organisation. Users join organisations through memberships and receive role-based permissions. Tenant-owned records carry an `organisation_id`.

The API must verify organisation membership before accessing tenant data. PostgreSQL Row-Level Security provides an additional database boundary. Do not rely on frontend filtering for tenant security.

Before production deployment, run automated integration tests against PostgreSQL to verify that users from one organisation cannot read, modify or delete another organisation's records. Review connection-pool handling and transaction-scoped tenant context as part of those tests.

## AI and operating costs

The software is open source. External services are not automatically free. OpenAI API usage, hosting, transcription, bandwidth and storage may incur charges. A self-hosted deployment should be able to configure its own provider credentials. Local model and local transcription adapters are planned; they are not represented as complete in this MVP.

Keep provider credentials on the server. Never expose API keys in browser code or `NEXT_PUBLIC_` environment variables.

## Project principles

- Free and open-source software.
- Self-hosting support.
- Church-owned data and exportability.
- Clear separation between the preacher's words, biblical text and AI-generated commentary.
- No fabricated sermon quotations or scripture references.
- Tenant isolation by design.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports, security reports, documentation and code contributions are welcome.

## Security

See [SECURITY.md](SECURITY.md). Do not report exploitable vulnerabilities in public issues.

## License

This project is licensed under GNU AGPL-3.0-only. See [LICENSE](LICENSE) and the official [license text](https://www.gnu.org/licenses/agpl-3.0.txt).

## Disclaimer

TheJust Note supports sermon documentation and study. AI-generated content may contain transcription errors, inaccurate interpretations or incorrect scripture references. Pastors and editors should review generated material before distribution. The software is provided without warranty.
