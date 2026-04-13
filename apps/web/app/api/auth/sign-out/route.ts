import { NextResponse } from "next/server";

import { SESSION_COOKIE_NAME } from "@/src/features/auth/lib/session-cookie";

export async function POST() {
  const response = NextResponse.json({ signedOut: true });

  response.cookies.set({
    name: SESSION_COOKIE_NAME,
    value: "",
    httpOnly: true,
    path: "/",
    sameSite: "lax",
    maxAge: 0,
    secure: process.env.NODE_ENV === "production",
  });

  return response;
}
