import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { DashboardShell } from "@/src/features/dashboard/components/dashboard-shell";
import { SESSION_COOKIE_NAME, decodeSessionCookie } from "@/src/features/auth/lib/session-cookie";

export default async function DashboardPage() {
  const cookieStore = await cookies();
  const session = decodeSessionCookie(cookieStore.get(SESSION_COOKIE_NAME)?.value);

  if (!session) {
    redirect("/login");
  }

  return <DashboardShell session={session} />;
}
