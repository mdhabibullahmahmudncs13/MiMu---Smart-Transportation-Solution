import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MiMu — Smart Transportation & Fleet Marketplace",
  description:
    "Everyday rides and commercial heavy-vehicle rentals in one unified marketplace.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-canvas text-ink antialiased">
        <a
          href="#main-content"
          className="visually-hidden focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:rounded-sm focus:bg-canvas focus:px-4 focus:py-2 focus:text-sm focus:font-semibold focus:text-ink focus:shadow-card-float focus:outline focus:outline-2 focus:outline-ink"
        >
          Skip to main content
        </a>
        {children}
      </body>
    </html>
  );
}
