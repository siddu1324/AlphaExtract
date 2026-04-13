export type AuthRole = "analyst" | "admin";

export type AuthProvider = "mock-firebase";

export type AuthUser = {
  uid: string;
  email: string;
  displayName: string;
  role: AuthRole;
};

export type AuthSession = {
  provider: AuthProvider;
  issuedAt: string;
  expiresAt: string;
  user: AuthUser;
};

export type SignInRequest = {
  email: string;
  displayName: string;
};

