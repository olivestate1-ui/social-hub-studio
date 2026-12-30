import type { Metadata } from "next";
import "./globals.css";
import { LanguageProvider } from "@/lib/LanguageContext";

export const metadata: Metadata = {
  title: "Social Hub — Olive Estate, GoOlivo & Multi-Brand Studio",
  description:
    "Multi-brand Social Hub & Built-in Video Studio for Olive Estate, GoOlivo, and unlimited future brands.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="hi" className="dark" suppressHydrationWarning>
      <body className="min-h-screen antialiased selection:bg-olive-500/30">
        <LanguageProvider>{children}</LanguageProvider>
      </body>
    </html>
  );
}
