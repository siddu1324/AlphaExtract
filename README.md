# AlphaExtract Live

AlphaExtract Live is a multimodal financial narrative intelligence platform for monitoring how company narratives evolve across earnings calls, filings, news, and social signals.

## Current MVP shape

- `apps/web`: analyst-facing Next.js shell for watchlists, dossier views, reports, and live console workflows
- `apps/api`: FastAPI service for seeded research workflows, ingestion, graph, drift, contradiction, reporting, and operator diagnostics
- local development defaults to mock adapters so the product remains runnable without cloud credentials
- the first deployment target is Vercel Services with web at `/` and API at `/backend`

## Monorepo layout

- `apps/web`: Next.js App Router frontend
- `apps/api`: FastAPI backend
- `packages/*`: shared TypeScript packages and tooling config
- `services/*`: reserved service modules for later phases
- `docs/*`: architecture notes, contracts, and decisions
- `tests/*`: shared integration, e2e, and fixture assets

## Local development

1. Install JavaScript dependencies with `npm install`
2. Create the API Conda environment with `conda env create -f apps/api/environment.yml`
3. Activate it when working on backend commands:
   - `conda activate alphaextract-live-api`
4. Copy env files:
   - `cp apps/web/.env.example apps/web/.env.local`
   - `cp apps/api/.env.example apps/api/.env`
5. Install the Playwright Chromium browser with `npx playwright install chromium`
6. Start both apps with `npm run dev`
7. Use either `http://127.0.0.1:3000` or `http://localhost:3000`; both are allowed by default.

## Release preflight

- Run `npm run preflight:release` before cutting a demo deploy.
- The preflight command validates the Vercel Services manifest, then runs:
  - web lint
  - API lint through the conda environment
  - web tests
  - API tests through the conda environment
- CI mirrors the same command in [.github/workflows/release-preflight.yml](/Users/siddharthareddy/Desktop/Developer/AlphaExtract/AlphaExtract/.github/workflows/release-preflight.yml).

## Deployment target

- Root deployment manifest: [vercel.json](/Users/siddharthareddy/Desktop/Developer/AlphaExtract/AlphaExtract/vercel.json)
- Target platform: Vercel Services
- Service routing:
  - `web` -> `/`
  - `api` -> `/backend`
- Deployed backend health URL becomes `/backend/api/v1/health`
- The web service resolves backend calls through Vercel's auto-provided `API_URL`, so no deployment-only rewrite logic is required in app code

### Vercel setup

1. Import the repo into Vercel.
2. Set the project Framework Preset to `Services`.
3. Keep `vercel.json` at the repo root as the only deployment manifest.
4. Add any required runtime env vars for optional Gemini or Neo4j modes in Vercel project settings.
5. Redeploy after env changes and verify with `GET /backend/api/v1/ops/runtime`.

## Operator diagnostics

- Health: `GET http://127.0.0.1:8000/api/v1/health`
- Runtime snapshot: `GET http://127.0.0.1:8000/api/v1/ops/runtime`
- Every API response now includes `X-Request-ID`
- Backend completion logs emit `request.completed` with the same request ID for correlation

Example:

```bash
curl -i http://127.0.0.1:8000/api/v1/ops/runtime
```

For deployed Vercel Services, use:

```bash
curl -i https://<your-deployment>/backend/api/v1/ops/runtime
```

The runtime snapshot shows:

- active adapter modes for ingestion, claim extraction, and graph storage
- whether optional Gemini and Neo4j runtimes are both enabled and configured
- allowed web origins
- the request correlation contract used by the web shell and backend logs

## Optional Gemini Runtime

- The default local mode remains `CLAIM_EXTRACTION_PROVIDER_MODE=mock`.
- To enable the real Vertex AI Gemini claim extraction path in the API environment:
  - `conda activate alphaextract-live-api`
  - `cd apps/api`
  - `pip install -e .[dev,gemini]`
  - set `CLAIM_EXTRACTION_PROVIDER_MODE=gemini`
  - set `GEMINI_PROJECT_ID`, and optionally override `GEMINI_LOCATION` or `GEMINI_MODEL`
- set `GOOGLE_APPLICATION_CREDENTIALS` to a service-account JSON path if ADC is not already configured
- If the Vertex SDK or credentials are missing, the API now returns a clear `503` instead of failing silently.

## Optional Neo4j Runtime

- The default local graph mode remains `GRAPH_STORE_MODE=mock`.
- To enable the real Neo4j claim graph store in the API environment:
  - `conda activate alphaextract-live-api`
  - `cd apps/api`
  - `pip install -e .[dev,neo4j]`
  - set `GRAPH_STORE_MODE=neo4j`
  - set `NEO4J_URI`, `NEO4J_USERNAME`, and `NEO4J_PASSWORD`
  - optionally override `NEO4J_DATABASE`
- If the Neo4j driver or connection settings are missing, the graph endpoints now return a clear `503`.

## Adapter mode matrix

| Area | Default mode | Real mode | Required configuration |
| --- | --- | --- | --- |
| Ingestion | `mock` | reserved for later providers | none in local MVP |
| Claim extraction | `mock` | `gemini` | `GEMINI_PROJECT_ID` plus Vertex credentials |
| Graph store | `mock` | `neo4j` | `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD` |

Use `GET /api/v1/ops/runtime` after changing env vars to confirm the backend sees the intended mode and configuration state.

## Troubleshooting

1. If the frontend shows `API Unavailable`, check `GET /api/v1/health` first.
2. If a request fails, copy the `X-Request-ID` from the browser network panel or `curl -i` output.
3. Match that value against the backend `request.completed` log entry to confirm which route and status code were returned.
4. Use `GET /api/v1/ops/runtime` to verify the backend is running in the expected adapter mode before debugging provider-specific failures.
5. For `503` responses, use the structured `recoveryHint` returned by the API as the first remediation step.
6. In Vercel Services, remember that the FastAPI service is mounted at `/backend`; route handlers should still only declare `/api/v1/...`.

## Validation

- Release preflight: `npm run preflight:release`
- Web app: `http://127.0.0.1:3000`
- Web app alternate: `http://localhost:3000`
- API health: `http://127.0.0.1:8000/api/v1/health`
- Deployed API health: `GET https://<your-deployment>/backend/api/v1/health`
- API runtime diagnostics: `http://127.0.0.1:8000/api/v1/ops/runtime`
- Deployed runtime diagnostics: `GET https://<your-deployment>/backend/api/v1/ops/runtime`
- Drift: `GET http://127.0.0.1:8000/api/v1/drift/company_nvda`
- Contradictions: `GET http://127.0.0.1:8000/api/v1/contradictions/company_nvda`
- Graph sync: `POST http://127.0.0.1:8000/api/v1/graph/company_nvda/sync`
- Frontend tests: `npm run test:web`
- Backend tests: `conda run -n alphaextract-live-api pytest`
- Backend lint: `conda run -n alphaextract-live-api ruff check apps/api`
- End-to-end tests: `npm run test:e2e`
