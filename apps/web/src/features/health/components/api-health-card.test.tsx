import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Provider } from "react-redux";
import { render, screen } from "@testing-library/react";

import { ApiHealthCard } from "@/src/features/health/components/api-health-card";
import { store } from "@/src/store/store";

function renderWithProviders() {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  });

  return render(
    <Provider store={store}>
      <QueryClientProvider client={queryClient}>
        <ApiHealthCard />
      </QueryClientProvider>
    </Provider>,
  );
}

describe("ApiHealthCard", () => {
  it("renders connected state when the API health endpoint succeeds", async () => {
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

    renderWithProviders();

    expect(await screen.findByText("API Connected")).toBeInTheDocument();
    expect(screen.getByText("alphaextract-live-api")).toBeInTheDocument();
    expect(screen.getByText("0.1.0")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith("/api/health", {
      cache: "no-store",
    });
  });

  it("renders degraded state when the API health endpoint fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({
          error: "Backend health check failed",
          details: "FastAPI is not running on http://127.0.0.1:8000",
        }),
      }),
    );

    renderWithProviders();

    expect(await screen.findByText("API Unavailable")).toBeInTheDocument();
    expect(screen.getByText("FastAPI is not running on http://127.0.0.1:8000")).toBeInTheDocument();
  });
});
