# Core API Step

This step introduces the first stateful backend workflows behind `/api/v1`.

## Added Routes

- `GET /api/v1/auth/me`
- `GET /api/v1/companies`
- `POST /api/v1/companies`
- `GET /api/v1/companies/{company_id}`
- `PATCH /api/v1/companies/{company_id}`
- `DELETE /api/v1/companies/{company_id}`
- `GET /api/v1/watchlist`
- `POST /api/v1/watchlist`
- `PATCH /api/v1/watchlist/{company_id}`
- `DELETE /api/v1/watchlist/{company_id}`
- `GET /api/v1/ingestion/jobs`
- `POST /api/v1/ingestion/transcript`
- `POST /api/v1/ingestion/filing`
- `POST /api/v1/ingestion/social`
- `GET /api/v1/reports/pre-earnings/{company_id}`
- `GET /api/v1/reports/post-earnings/{company_id}`

## Current Runtime Shape

- All routes use a request-accessible in-memory service container.
- Seed data is loaded from `tests/fixtures/domain_entities.json`.
- State is deterministic per app instance, which keeps tests isolated and local development runnable.

## Next Migration Path

- Swap the in-memory repositories for Firestore, GCS, and job orchestration adapters without changing the route surface.
