import type { AuthSession } from "@alphaextract/shared-types";

type AuthGuardDecision =
  | {
      action: "allow";
    }
  | {
      action: "redirect";
      destination: string;
    };

const PROTECTED_PREFIXES = ["/dashboard"];

function isProtectedPath(pathname: string): boolean {
  return PROTECTED_PREFIXES.some(
    (prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`),
  );
}

export function resolveAuthGuard(pathname: string, session: AuthSession | null): AuthGuardDecision {
  if (pathname.startsWith("/login") && session) {
    return {
      action: "redirect",
      destination: "/dashboard",
    };
  }

  if (isProtectedPath(pathname) && !session) {
    const next = encodeURIComponent(pathname);

    return {
      action: "redirect",
      destination: `/login?next=${next}`,
    };
  }

  return {
    action: "allow",
  };
}
