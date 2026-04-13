# End-to-End Tests

Playwright coverage for the authenticated analyst workflow lives here.

- `analyst-workflow.spec.ts` verifies:
  - protected-route redirect to login
  - sign-in to dashboard
  - navigation to dossier and report views
  - live console event surfacing

Run with `npm run test:e2e` after installing Playwright and Chromium.
