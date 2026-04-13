import { GET } from "@/app/api/health/route";

function jsonResponse(status: number, payload: unknown): Response {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json",
    },
  });
}

describe("health route", () => {
  it("returns a standardized proxy error envelope when the backend health endpoint fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        jsonResponse(503, {
          detail: "health service unavailable",
        }),
      ),
    );

    const response = await GET();
    const payload = (await response.json()) as {
      error: string;
      details: string;
      status: number;
      source: string;
      upstreamPath: string;
      upstreamStatus: number | null;
      recoveryHint: string;
    };

    expect(response.status).toBe(503);
    expect(payload.error).toBe("Backend health check failed");
    expect(payload.details).toBe("health service unavailable");
    expect(payload.status).toBe(503);
    expect(payload.source).toBe("fastapi");
    expect(payload.upstreamPath).toBe("/api/v1/health");
    expect(payload.upstreamStatus).toBe(503);
    expect(payload.recoveryHint).toContain("FastAPI");
  });
});
