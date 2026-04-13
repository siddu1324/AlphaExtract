# Decision Record 0005: Release Preflight Automation

- Status: accepted
- Date: 2026-04-12

## Decision

Standardize demo-release validation behind a single root command, `npm run preflight:release`, and mirror that exact command in GitHub Actions.

## Details

- The preflight command validates the Vercel Services deployment manifest first.
- It then runs web lint, API lint, web tests, and API tests.
- API validation continues to use the `alphaextract-live-api` conda environment so local and CI execution paths stay aligned.

## Rationale

- The repo already has multiple runtime surfaces and packaging assumptions.
- A release candidate should fail fast on manifest drift before running the more expensive test suites.
- CI should execute the same command developers run locally to minimize environment-specific drift.
