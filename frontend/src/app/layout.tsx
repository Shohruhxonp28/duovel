import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Providers } from "@/components/layout/Providers";

const inter = Inter({ subsets: ["latin", "cyrillic"], variable: "--font-inter" });

export const metadata: Metadata = {
  title: "DUOVEL — Discover Uzbekistan",
  description:
    "AI-powered tourism, discovery and local business platform for Uzbekistan. Find restaurants, hotels, attractions and more.",
  keywords: ["Uzbekistan", "tourism", "restaurants", "hotels", "Tashkent", "travel"],
  authors: [{ name: "DUOVEL" }],
  openGraph: {
    title: "DUOVEL — Discover Uzbekistan",
    description: "Discover the best places in Uzbekistan",
    type: "website",
    locale: "en_US",
    alternateLocale: ["ru_RU", "uz_UZ"],
  },
  twitter: { card: "summary_large_image", title: "DUOVEL" },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  maximumScale: 1,
  themeColor: "#6366f1",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <meta name="telegram-mini-app" content="true" />
      </head>
      <body className={`${inter.variable} font-sans antialiased bg-white dark:bg-slate-950`}>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
