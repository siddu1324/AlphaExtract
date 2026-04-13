import type { AuthSession } from "@alphaextract/shared-types";

export const SESSION_COOKIE_NAME = "alphaextract_live_session";

export function encodeSessionCookie(session: AuthSession): string {
  return encodeURIComponent(JSON.stringify(session));
}

export function decodeSessionCookie(value?: string | null): AuthSession | null {
  if (!value) {
    return null;
  }

  try {
    return JSON.parse(decodeURIComponent(value)) as AuthSession;
  } catch {
    return null;
  }
}
