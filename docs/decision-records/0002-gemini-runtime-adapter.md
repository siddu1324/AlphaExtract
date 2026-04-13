# Decision Record 0002: Optional Gemini Runtime Adapter

- Status: accepted
- Date: 2026-04-12

## Decision

Implement the real Gemini claim-extraction path as an optional Vertex AI runtime adapter behind the existing provider seam.

## Details

- `mock` remains the default local mode.
- `gemini` mode now attempts to build a Vertex AI runtime client dynamically.
- The Vertex AI SDK is treated as an optional dependency instead of a required base install.
- Runtime failures caused by missing SDK or configuration are translated into explicit `503` API responses.

## Rationale

- Local development and CI must remain runnable without Google Cloud credentials.
- The registry/provider seam should stay stable while real providers are introduced incrementally.
- Optional import loading avoids forcing every developer machine to install cloud SDK dependencies before they are needed.
