import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "WAGE.md — the salary index built from federal filings",
  description:
    "DOL-verified salaries by company, role, and level. Agent-discoverable, every number cited.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-white text-neutral-900 antialiased">
        <header className="border-b border-neutral-200">
          <nav className="mx-auto flex max-w-4xl items-center justify-between px-6 py-4 text-sm">
            <Link href="/" className="font-semibold tracking-tight">
              WAGE.md
            </Link>
            <div className="flex gap-5 text-neutral-600">
              <Link href="/negotiate">Negotiate</Link>
              <Link href="/briefs">Index</Link>
              <Link href="/about">About</Link>
            </div>
          </nav>
        </header>
        <main className="mx-auto max-w-4xl px-6 py-12">{children}</main>
        <footer className="mx-auto max-w-4xl px-6 py-10 text-xs text-neutral-400">
          Built with Nimble · ClickHouse · Senso · Lapdog · Gemini.
        </footer>
      </body>
    </html>
  );
}
