import type { AuthSession } from "@alphaextract/shared-types";

import { configureStore } from "@reduxjs/toolkit";
import { render, screen } from "@testing-library/react";
import { Provider } from "react-redux";

import { DashboardShell } from "@/src/features/dashboard/components/dashboard-shell";
import { watchlistReducer } from "@/src/features/watchlist/store/watchlist-slice";

const { replaceMock, refreshMock } = vi.hoisted(() => ({
  replaceMock: vi.fn(),
  refreshMock: vi.fn(),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({
    replace: replaceMock,
    refresh: refreshMock,
  }),
}));

vi.mock("@/src/features/auth/lib/auth-client", () => ({
  authClient: {
    signOut: vi.fn(),
  },
}));

const session: AuthSession = {
  provider: "mock-firebase",
  issuedAt: "2026-04-12T00:00:00Z",
  expiresAt: "2026-04-12T12:00:00Z",
  user: {
    uid: "user_jordan_analyst",
    email: "analyst@alphaextract.ai",
    displayName: "Jordan Analyst",
    role: "analyst",
  },
};

function renderWithStore() {
  const store = configureStore({
    reducer: {
      appShell: (state = { lastHealthCheck: null }) => state,
      watchlist: watchlistReducer,
    },
    preloadedState: {
      appShell: { lastHealthCheck: null },
      watchlist: { items: [] },
    },
  });

  return render(
    <Provider store={store}>
      <DashboardShell session={session} />
    </Provider>,
  );
}

describe("DashboardShell", () => {
  it("renders an operator-facing empty state when the watchlist is empty", () => {
    renderWithStore();

    expect(screen.getByText("Watchlist empty")).toBeInTheDocument();
    expect(
      screen.getByText("No companies are being tracked yet. Seed or connect a watchlist to start daily monitoring."),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Return to login" })).toHaveAttribute("href", "/login");
  });
});
