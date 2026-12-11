# Security policy

TheJust Note is an early-stage project. Do not use it for sensitive or confidential recordings in production until the deployment has undergone a security review.

## Reporting a vulnerability

Please do not publish exploitable security details in a public issue. Contact the repository maintainers privately through the security contact configured in the GitHub repository, or use GitHub's private vulnerability reporting feature when enabled.

Include the affected component, impact, reproduction steps and any suggested mitigation. Do not include real user data, sermon recordings, access tokens or secrets.

## Security priorities

- Organisation-level access checks on every tenant-owned resource.
- PostgreSQL Row-Level Security and transaction-scoped tenant context.
- Secure password hashing and token lifecycle management.
- Server-side secret handling.
- Private audio storage and signed access URLs.
- Upload size/type validation and malware scanning.
- Rate limiting, audit logging, backups and monitoring.
- Automated cross-tenant access tests.
