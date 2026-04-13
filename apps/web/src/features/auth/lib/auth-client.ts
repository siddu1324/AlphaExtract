import type { AuthSession, SignInRequest } from "@alphaextract/shared-types";

type SessionEnvelope = {
  session: AuthSession | null;
};

type ErrorEnvelope = {
  error: string;
};

async function readJson<T>(response: Response): Promise<T | null> {
  try {
    return (await response.json()) as T;
  } catch {
    return null;
  }
}

export interface AuthClient {
  getSession(): Promise<AuthSession | null>;
  signIn(input: SignInRequest): Promise<AuthSession>;
  signOut(): Promise<void>;
}

export const authClient: AuthClient = {
  async getSession() {
    const response = await fetch("/api/auth/session", {
      cache: "no-store",
    });

    if (!response.ok) {
      return null;
    }

    const payload = await readJson<SessionEnvelope>(response);

    return payload?.session ?? null;
  },

  async signIn(input) {
    const response = await fetch("/api/auth/sign-in", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(input),
    });

    if (!response.ok) {
      const payload = await readJson<ErrorEnvelope>(response);

      throw new Error(payload?.error ?? "Unable to sign in");
    }

    const payload = await readJson<SessionEnvelope>(response);

    if (!payload?.session) {
      throw new Error("Unable to establish a session");
    }

    return payload.session;
  },

  async signOut() {
    await fetch("/api/auth/sign-out", {
      method: "POST",
    });
  },
};
