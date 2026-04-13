import { NextResponse, type NextRequest } from "next/server";

import { resolveAuthGuard } from "@/src/features/auth/lib/auth-guard";
import { SESSION_COOKIE_NAME, decodeSessionCookie } from "@/src/features/auth/lib/session-cookie";

export function middleware(request: NextRequest) {
  const session = decodeSessionCookie(request.cookies.get(SESSION_COOKIE_NAME)?.value);
  const decision = resolveAuthGuard(request.nextUrl.pathname, session);

  if (decision.action === "redirect") {
    return NextResponse.redirect(new URL(decision.destination, request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/dashboard/:path*", "/login"],
};
