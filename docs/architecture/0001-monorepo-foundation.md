# ADR 0001: Monorepo Foundation

- Status: accepted
- Date: 2026-04-11

## Decision

Use a polyglot monorepo with:

- `npm` workspaces for the Next.js frontend and shared TypeScript packages
- Conda for the Python environment and package installation
- `apps/web` and `apps/api` as the initial runtime entrypoints
- reserved `packages`, `services`, `infra`, `docs`, and `tests` directories for stable growth

## Rationale

- `npm` is already installed in the environment and supports workspaces without adding another JavaScript package manager.
- Conda is available in the environment and provides a project-scoped Python environment without requiring access to the sandbox-restricted `uv` cache path.
- Docker is intentionally deferred because the local environment does not currently provide a container runtime.
