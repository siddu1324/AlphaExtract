import type { AuthSession, SignInRequest } from "@alphaextract/shared-types";

import { NextResponse } from "next/server";

import { SESSION_COOKIE_NAME, encodeSessionCookie } from "@/src/features/auth/lib/session-cookie";

function createMockSession(input: SignInRequest): AuthSession {
  const now = new Date();
  const expiresAt = new Date(now.getTime() + 12 * 60 * 60 * 1000);
  const localPart = input.email.split("@")[0] ?? "analyst";

  return {
    provider: "mock-firebase",
    issuedAt: now.toISOString(),
    expiresAt: expiresAt.toISOString(),
    user: {
      uid: `user_${localPart.replace(/[^a-z0-9]/gi, "_").toLowerCase()}`,
      email: input.email,
      displayName: input.displayName,
      role: "analyst",
    },
  };
}

export async function POST(request: Request) {
  const payload = (await request.json().catch(() => null)) as SignInRequest | null;

  if (!payload?.email || !payload?.displayName) {
    return NextResponse.json(
      {
        error: "Both email and display name are required.",
      },
      { status: 400 },
    );
  }

  const session = createMockSession(payload);
  const response = NextResponse.json({ session });

  response.cookies.set({
    name: SESSION_COOKIE_NAME,
    value: encodeSessionCookie(session),
    httpOnly: true,
    path: "/",
    sameSite: "lax",
    maxAge: 12 * 60 * 60,
    secure: process.env.NODE_ENV === "production",
  });

  return response;
}
