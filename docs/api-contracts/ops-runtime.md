# Runtime Diagnostics Contract

`GET /api/v1/ops/runtime` exposes the backend's operator-facing runtime snapshot.

## Purpose

- confirm which adapter modes the API is currently using
- distinguish "enabled" from merely "configured" optional providers
- expose request-correlation rules used across the backend and web shell
- give operators one deterministic place to validate local env changes

## Response shape

```json
{
  "service": "alphaextract-live-api",
  "version": "0.1.0",
  "environment": "local",
  "adapter_modes": {
    "ingestion": "mock",
    "claim_extraction": "mock",
    "graph_store": "mock"
  },
  "provider_readiness": {
    "gemini": {
      "enabled": false,
      "configured": false,
      "required_env_vars": ["GEMINI_PROJECT_ID"]
    },
    "neo4j": {
      "enabled": false,
      "configured": false,
      "required_env_vars": ["NEO4J_URI", "NEO4J_USERNAME", "NEO4J_PASSWORD"]
    }
  },
  "request_correlation": {
    "header_name": "X-Request-ID",
    "log_event": "request.completed"
  },
  "allowed_web_origins": [
    "http://127.0.0.1:3000",
    "http://localhost:3000"
  ]
}
```

## Operator guidance

- `enabled=true` means the runtime is actively using that provider mode.
- `configured=true` means the minimum env surface is present for that provider.
- `enabled=false` with `configured=true` means credentials are present but the backend is still running a mock mode.
- use this endpoint immediately after changing `.env` values to verify the process picked them up.
