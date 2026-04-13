import { readFileSync } from "node:fs";
import path from "node:path";

const rootDir = process.cwd();
const vercelConfigPath = path.join(rootDir, "vercel.json");

function fail(message) {
  console.error(message);
  process.exit(1);
}

function assert(condition, message) {
  if (!condition) {
    fail(message);
  }
}

const vercelConfig = JSON.parse(readFileSync(vercelConfigPath, "utf-8"));
const services = vercelConfig.experimentalServices;

assert(services, "Missing experimentalServices in vercel.json.");
assert(services.web, "Missing web service in vercel.json.");
assert(services.api, "Missing api service in vercel.json.");

assert(services.web.entrypoint === "apps/web", "The web service must point to apps/web.");
assert(services.web.routePrefix === "/", "The web service must be mounted at '/'.");
assert(
  services.api.entrypoint === "apps/api/app/main.py",
  "The api service must point to apps/api/app/main.py.",
);
assert(
  services.api.routePrefix === "/backend",
  "The api service must be mounted at '/backend'.",
);
assert(
  Array.isArray(services.api.includeFiles),
  "The api service must declare includeFiles for seeded deployment assets.",
);
assert(
  services.api.includeFiles.includes("tests/fixtures/domain_entities.json"),
  "The api service must include tests/fixtures/domain_entities.json for seeded runtime boot.",
);

console.log("Vercel Services manifest is valid for AlphaExtract Live.");
