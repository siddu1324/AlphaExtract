import { render, screen } from "@testing-library/react";

import { OperatorFallbackPanel } from "@/src/components/operator-fallback-panel";
import { ProxyRequestError } from "@/src/lib/proxy-error";

describe("OperatorFallbackPanel", () => {
  it("renders operator-facing proxy metadata and recovery actions", () => {
    render(
      <OperatorFallbackPanel
        eyebrow="Dossier"
        title="Company intelligence unavailable"
        description="The operator surface could not load the requested dossier."
        error={
          new ProxyRequestError({
            message: "FastAPI is not running on http://127.0.0.1:8000",
            status: 503,
            source: "fastapi",
            upstreamPath: "/api/v1/graph/company_nvda",
            upstreamStatus: null,
            recoveryHint: "Verify the FastAPI service is running.",
          })
        }
        actions={[
          { href: "/dashboard", label: "Back to dashboard" },
          { href: "/dashboard/company/company_nvda/live", label: "Open live console" },
        ]}
      />,
    );

    expect(screen.getByText("Company intelligence unavailable")).toBeInTheDocument();
    expect(screen.getByText("FastAPI is not running on http://127.0.0.1:8000")).toBeInTheDocument();
    expect(screen.getByText("fastapi")).toBeInTheDocument();
    expect(screen.getByText("/api/v1/graph/company_nvda")).toBeInTheDocument();
    expect(screen.getByText("Verify the FastAPI service is running.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Back to dashboard" })).toHaveAttribute(
      "href",
      "/dashboard",
    );
    expect(screen.getByRole("link", { name: "Open live console" })).toHaveAttribute(
      "href",
      "/dashboard/company/company_nvda/live",
    );
  });
});
