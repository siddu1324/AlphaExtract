import { ProxyRequestError, readProxyError } from "@/src/lib/proxy-error";

function jsonResponse(status: number, payload: unknown): Response {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json",
    },
  });
}

describe("proxy-error", () => {
  it("hydrates a proxy request error with metadata from the envelope", async () => {
    const response = jsonResponse(503, {
      error: "Backend company intelligence failed",
      details: "FastAPI is not running on http://127.0.0.1:8000",
      status: 503,
      source: "fastapi",
      upstreamPath: "/api/v1/graph/company_nvda",
      upstreamStatus: null,
      recoveryHint: "Verify the FastAPI service is running.",
    });

    const error = await readProxyError(response, {
      fallbackMessage: "Company intelligence request failed",
    });

    expect(error).toBeInstanceOf(ProxyRequestError);
    expect(error.message).toBe("FastAPI is not running on http://127.0.0.1:8000");
    expect(error.status).toBe(503);
    expect(error.source).toBe("fastapi");
    expect(error.upstreamPath).toBe("/api/v1/graph/company_nvda");
    expect(error.recoveryHint).toBe("Verify the FastAPI service is running.");
  });
});
