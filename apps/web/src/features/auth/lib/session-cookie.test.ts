import type { AuthSession } from "@alphaextract/shared-types";

import { decodeSessionCookie, encodeSessionCookie } from "@/src/features/auth/lib/session-cookie";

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

describe("session-cookie", () => {
  it("round-trips a session payload through the cookie encoder", () => {
    const encoded = encodeSessionCookie(session);

    expect(decodeSessionCookie(encoded)).toEqual(session);
  });

  it("returns null for malformed cookie values", () => {
    expect(decodeSessionCookie("not-a-valid-session")).toBeNull();
  });
});
