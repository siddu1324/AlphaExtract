import { expect, test, type Page } from "@playwright/test";

async function signInAsAnalyst(page: Page, next = "/dashboard"): Promise<void> {
  await page.goto(`/login?next=${encodeURIComponent(next)}`);
  await page.getByLabel("Work email").fill("analyst@alphaextract.ai");
  await page.getByLabel("Display name").fill("Jordan Analyst");
  await Promise.all([
    page.waitForURL((url) => !url.pathname.startsWith("/login")),
    page.getByRole("button", { name: "Continue to dashboard" }).click(),
  ]);
}

test("redirects unauthenticated analysts from the dashboard to login", async ({ page }) => {
  await page.goto("/dashboard");

  await expect(page).toHaveURL(/\/login\?next=%2Fdashboard/);
  await expect(page.getByRole("heading", { name: "Analyst sign in" })).toBeVisible();
});

test("supports the analyst workflow across dashboard, dossier, and report views", async ({
  page,
}) => {
  await signInAsAnalyst(page);

  await expect(page).toHaveURL(/\/dashboard$/);
  await expect(page.getByRole("heading", { name: "AlphaExtract Live dashboard" })).toBeVisible();
  await expect(page.getByText("NVIDIA", { exact: false })).toBeVisible();

  await page.getByRole("link", { name: "Open dossier" }).first().click();

  await expect(page).toHaveURL(/\/dashboard\/company\/company_nvda$/);
  await expect(page.getByRole("heading", { name: "NVIDIA Corporation" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Topic movement" })).toBeVisible();

  await page.getByRole("link", { name: "Open report" }).click();

  await expect(page).toHaveURL(/\/dashboard\/company\/company_nvda\/report\?type=post_earnings/);
  await expect(page.getByText("Post-earnings report")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Executive Summary" })).toBeVisible();
});

test("reveals seeded live console events for a signed-in analyst", async ({ page }) => {
  await signInAsAnalyst(page, "/dashboard/company/company_nvda/live");

  await expect(page).toHaveURL(/\/dashboard\/company\/company_nvda\/live$/);
  await expect(page.getByRole("heading", { name: "Live earnings console" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Simulated transcript stream" })).toBeVisible();
  await expect(
    page.getByText("Management highlighted sustained AI demand and supply constraints."),
  ).toBeVisible();

  await expect(
    page.getByText("Delivery became less stable when discussing gross margin normalization.").first(),
  ).toBeVisible({ timeout: 10_000 });
  await expect(
    page.getByText(
      "Three separate analysts pushed on whether mix and packaging costs would compress gross margin through the second half.",
    ).first(),
  ).toBeVisible({ timeout: 10_000 });
});
