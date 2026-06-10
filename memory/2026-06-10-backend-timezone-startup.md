# Backend Timezone Startup Failure

Date: 2026-06-10

Symptom: `web`, `worker`, and `beat` fail at Django settings startup with `ValueError: Incorrect timezone setting: America/Buenos_Aires`.

Root cause: `America/Buenos_Aires` is a historical alias that is not available in `python:3.13-slim`'s timezone database. The canonical IANA name `America/Argentina/Buenos_Aires` resolves successfully in the same base image.

Fix:
- Changed Django `TIME_ZONE` to `America/Argentina/Buenos_Aires`.
- Added a backend regression test that resolves `settings.TIME_ZONE` with `zoneinfo.ZoneInfo`.

Evidence:
- `docker run --rm python:3.13-slim ... ZoneInfo('America/Buenos_Aires')` fails with `ZoneInfoNotFoundError`.
- `docker run --rm python:3.13-slim ... ZoneInfo('America/Argentina/Buenos_Aires')` prints `timezone ok`.
- `python -m pytest` passes: 4 passed.

Status: DONE_WITH_CONCERNS

Concern: Full `docker compose build web` on the local Windows workstation hung and was stopped after timeout; the root cause was independently reproduced and verified with the same Python base image.
