import type { AuthSession } from "@alphaextract/shared-types";

import { resolveAuthGuard } from "@/src/features/auth/lib/auth-guard";

const session: AuthSession = {
  provider: "mock-firebase",
  issuedAt: "2026-04-11T18:30:00Z",
  expiresAt: "2026-04-12T18:30:00Z",
  user: {
    uid: "user_analyst_001",
    email: "analyst@alphaextract.ai",
    displayName: "Jordan Analyst",
    role: "analyst",
  },
};

describe("resolveAuthGuard", () => {
  it("redirects unauthenticated users away from protected routes", () => {
    expect(resolveAuthGuard("/dashboard", null)).toEqual({
      action: "redirect",
      destination: "/login?next=%2Fdashboard",
    });
  });

  it("redirects authenticated users away from login", () => {
    expect(resolveAuthGuard("/login", session)).toEqual({
      action: "redirect",
      destination: "/dashboard",
    });
  });

  it("allows authenticated users to access the dashboard", () => {
    expect(resolveAuthGuard("/dashboard", session)).toEqual({
      action: "allow",
    });
  });
});
