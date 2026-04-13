import { getHealth } from "@/src/features/health/api/get-health";
import { ProxyRequestError } from "@/src/lib/proxy-error";

describe("getHealth", () => {
  it("calls the same-origin proxy health endpoint", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        status: "ok",
        service: "alphaextract-live-api",
        version: "0.1.0",
        environment: "local",
      }),
    });

    vi.stubGlobal("fetch", fetchMock);

    await getHealth();

    expect(fetchMock).toHaveBeenCalledWith("/api/health", {
      cache: "no-store",
    });
  });

  it("surfaces backend proxy error details when available", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({
          error: "Backend health check failed",
          details: "upstream api unavailable",
          status: 503,
          source: "fastapi",
          upstreamPath: "/api/v1/health",
          upstreamStatus: null,
          recoveryHint: "Verify the FastAPI service is running.",
        }),
      }),
    );

    await expect(getHealth()).rejects.toMatchObject<Partial<ProxyRequestError>>({
      message: "upstream api unavailable",
      status: 503,
      source: "fastapi",
      upstreamPath: "/api/v1/health",
      recoveryHint: "Verify the FastAPI service is running.",
    });
  });
});
