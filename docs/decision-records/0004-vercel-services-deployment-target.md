# Decision Record 0004: Vercel Services Deployment Target

- Status: accepted
- Date: 2026-04-12

## Decision

Target the first reproducible demo deployment at Vercel Services, with:

- `apps/web` mounted at `/`
- `apps/api` mounted at `/backend`

## Details

- The root `vercel.json` is the single deployment manifest.
- The web server resolves backend calls through `API_URL` when running inside Vercel Services.
- The FastAPI service keeps its existing route surface under `/api/v1/*`; the deployment prefix is added by Vercel and must not be hardcoded into route handlers.
- The API service explicitly includes `tests/fixtures/domain_entities.json` so the seeded demo runtime remains bootable in deployment.

## Rationale

- The product is already structured as a monorepo with a Next.js frontend and FastAPI backend.
- Vercel Services matches that topology without forcing a repo restructure or a separate demo-only backend host.
- The web shell already proxies backend calls server-side, so same-domain deployment keeps CORS and browser networking simple.
