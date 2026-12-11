# Contributing to TheJust Note

Thank you for helping make sermon documentation tools accessible to churches.

## Before you start

- Check existing issues before opening a new one.
- For substantial changes, open an issue first to discuss the approach.
- Do not include real sermon recordings, private transcripts, API keys or personal data in issues, pull requests or tests.

## Development guidelines

- Keep organisation boundaries explicit in every tenant-owned API operation.
- Add PostgreSQL integration tests for changes to tenant-scoped queries or policies.
- Validate AI output with typed schemas. Never treat model output as trusted input.
- Keep provider keys on the server.
- Document new environment variables in `.env.example`.
- Keep README and architecture documentation in sync with implementation.

## Pull requests

Include:

1. A clear description of the problem and solution.
2. Tests or a reason tests are not applicable.
3. Database migration notes, where relevant.
4. Screenshots for visible UI changes.
5. Any security, privacy or data-migration implications.

By submitting a contribution, you agree that your contribution is provided under the project's AGPL-3.0-only license. You retain copyright in your contribution.
