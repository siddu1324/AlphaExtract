import { fireEvent, render, screen, waitFor } from "@testing-library/react";

import { LoginForm } from "@/src/features/auth/components/login-form";

const { replaceMock, refreshMock, signInMock } = vi.hoisted(() => ({
  replaceMock: vi.fn(),
  refreshMock: vi.fn(),
  signInMock: vi.fn(),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({
    replace: replaceMock,
    refresh: refreshMock,
  }),
  useSearchParams: () => new URLSearchParams("next=/dashboard"),
}));

vi.mock("@/src/features/auth/lib/auth-client", () => ({
  authClient: {
    signIn: signInMock,
    signOut: vi.fn(),
    getSession: vi.fn(),
  },
}));

describe("LoginForm", () => {
  beforeEach(() => {
    replaceMock.mockReset();
    refreshMock.mockReset();
    signInMock.mockReset();
  });

  it("submits credentials through the auth client and redirects to the next route", async () => {
    signInMock.mockResolvedValue({
      provider: "mock-firebase",
      issuedAt: "2026-04-11T18:30:00Z",
      expiresAt: "2026-04-12T18:30:00Z",
      user: {
        uid: "user_analyst_001",
        email: "analyst@alphaextract.ai",
        displayName: "Jordan Analyst",
        role: "analyst",
      },
    });

    render(<LoginForm />);

    fireEvent.change(screen.getByLabelText("Work email"), {
      target: { value: "analyst@alphaextract.ai" },
    });
    fireEvent.change(screen.getByLabelText("Display name"), {
      target: { value: "Jordan Analyst" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Continue to dashboard" }));

    await waitFor(() =>
      expect(signInMock).toHaveBeenCalledWith({
        email: "analyst@alphaextract.ai",
        displayName: "Jordan Analyst",
      }),
    );

    expect(replaceMock).toHaveBeenCalledWith("/dashboard");
    expect(refreshMock).toHaveBeenCalled();
  });

  it("renders an actionable error when sign-in fails", async () => {
    signInMock.mockRejectedValue(new Error("Demo sign-in failed"));

    render(<LoginForm />);

    fireEvent.change(screen.getByLabelText("Work email"), {
      target: { value: "analyst@alphaextract.ai" },
    });
    fireEvent.change(screen.getByLabelText("Display name"), {
      target: { value: "Jordan Analyst" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Continue to dashboard" }));

    expect(await screen.findByText("Demo sign-in failed")).toBeInTheDocument();
  });
});
