import type { Metadata } from "next";
import type { ReactNode } from "react";

import "./globals.css";

import { AppProviders } from "@/src/providers/app-providers";

export const metadata: Metadata = {
  title: "AlphaExtract Live",
  description:
    "Financial narrative intelligence for monitoring drift, contradiction, and signal change.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slateNight text-slate-100 antialiased">
        <AppProviders>{children}</AppProviders>
      </body>
    </html>
  );
}
