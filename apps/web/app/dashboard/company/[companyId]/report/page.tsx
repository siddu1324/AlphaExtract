import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { SESSION_COOKIE_NAME, decodeSessionCookie } from "@/src/features/auth/lib/session-cookie";
import { CompanyReportPage } from "@/src/features/report/components/company-report-page";
import { coerceReportType } from "@/src/features/report/lib/coerce-report-type";

export default async function CompanyReportRoute({
  params,
  searchParams,
}: {
  params: Promise<{ companyId: string }>;
  searchParams: Promise<{ type?: string }>;
}) {
  const [{ companyId }, resolvedSearchParams] = await Promise.all([params, searchParams]);
  const reportType = coerceReportType(resolvedSearchParams.type);
  const cookieStore = await cookies();
  const session = decodeSessionCookie(cookieStore.get(SESSION_COOKIE_NAME)?.value);

  if (!session) {
    redirect(
      `/login?next=${encodeURIComponent(`/dashboard/company/${companyId}/report?type=${reportType}`)}`,
    );
  }

  return <CompanyReportPage companyId={companyId} reportType={reportType} />;
}
