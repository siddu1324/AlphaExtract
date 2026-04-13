import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { SESSION_COOKIE_NAME, decodeSessionCookie } from "@/src/features/auth/lib/session-cookie";
import { CompanyIntelligencePage } from "@/src/features/company/components/company-intelligence-page";

export default async function CompanyPage({
  params,
}: {
  params: Promise<{ companyId: string }>;
}) {
  const { companyId } = await params;
  const cookieStore = await cookies();
  const session = decodeSessionCookie(cookieStore.get(SESSION_COOKIE_NAME)?.value);

  if (!session) {
    redirect(`/login?next=${encodeURIComponent(`/dashboard/company/${companyId}`)}`);
  }

  return <CompanyIntelligencePage companyId={companyId} />;
}
