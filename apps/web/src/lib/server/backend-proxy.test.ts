import path from "node:path";
import { readFileSync } from "node:fs";

import { resolveApiBaseUrl } from "@/src/lib/server/backend-proxy";

type EnvMap = Partial<
  Record<"API_BASE_URL" | "API_URL" | "NEXT_PUBLIC_API_BASE_URL", string>
>;

function readVercelConfig(): {
  experimentalServices: {
    web: {
      entrypoint: string;
      routePrefix: string;
    };
    api: {
      entrypoint: string;
      routePrefix: string;
      includeFiles?: string[];
    };
  };
} {
  const file = readFileSync(path.resolve(process.cwd(), "../../vercel.json"), "utf-8");

  return JSON.parse(file) as {
    experimentalServices: {
      web: {
        entrypoint: string;
        routePrefix: string;
      };
      api: {
        entrypoint: string;
        routePrefix: string;
        includeFiles?: string[];
      };
    };
  };
}

describe("backend-proxy deployment packaging", () => {
  it("prefers explicit and service-aware API base URLs in the right order", () => {
    expect(
      resolveApiBaseUrl({
        API_BASE_URL: "http://override.internal:9000",
        API_URL: "https://alphaextract.vercel.app/backend",
        NEXT_PUBLIC_API_BASE_URL: "/backend",
      } as EnvMap),
    ).toBe("http://override.internal:9000");

    expect(
      resolveApiBaseUrl({
        API_URL: "https://alphaextract.vercel.app/backend",
        NEXT_PUBLIC_API_BASE_URL: "http://127.0.0.1:8000",
      } as EnvMap),
    ).toBe("https://alphaextract.vercel.app/backend");

    expect(
      resolveApiBaseUrl({
        NEXT_PUBLIC_API_BASE_URL: "http://127.0.0.1:8000",
      } as EnvMap),
    ).toBe("http://127.0.0.1:8000");

    expect(resolveApiBaseUrl({} as EnvMap)).toBe("http://127.0.0.1:8000");
  });

  it("declares a Vercel Services manifest for the web and FastAPI apps", () => {
    const config = readVercelConfig();

    expect(config.experimentalServices.web.entrypoint).toBe("apps/web");
    expect(config.experimentalServices.web.routePrefix).toBe("/");
    expect(config.experimentalServices.api.entrypoint).toBe("apps/api/app/main.py");
    expect(config.experimentalServices.api.routePrefix).toBe("/backend");
    expect(config.experimentalServices.api.includeFiles).toContain(
      "tests/fixtures/domain_entities.json",
    );
  });
});
