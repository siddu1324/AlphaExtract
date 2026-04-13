import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { SESSION_COOKIE_NAME, decodeSessionCookie } from "@/src/features/auth/lib/session-cookie";
import { CompanyLiveConsolePage } from "@/src/features/live/components/company-live-console-page";

export default async function CompanyLivePage({
  params,
}: {
  params: Promise<{ companyId: string }>;
}) {
  const { companyId } = await params;
  const cookieStore = await cookies();
  const session = decodeSessionCookie(cookieStore.get(SESSION_COOKIE_NAME)?.value);

  if (!session) {
    redirect(`/login?next=${encodeURIComponent(`/dashboard/company/${companyId}/live`)}`);
  }

  return <CompanyLiveConsolePage companyId={companyId} />;
}
