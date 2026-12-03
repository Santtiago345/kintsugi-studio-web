import { Analytics } from "@vercel/analytics/react";
import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import "./globals.css";

const montserrat = localFont({
  src: "./fonts/montserrat-var.woff2",
  weight: "100 900",
  style: "normal",
  variable: "--font-montserrat",
  display: "swap",
  fallback: ["system-ui", "sans-serif"],
});

const cormorant = localFont({
  src: [
    {
      path: "./fonts/cormorant-garamond-var.woff2",
      weight: "300 700",
      style: "normal",
    },
    {
      path: "./fonts/cormorant-garamond-italic-var.woff2",
      weight: "300 700",
      style: "italic",
    },
  ],
  variable: "--font-cormorant",
  display: "swap",
  fallback: ["Georgia", "serif"],
});

const greatVibes = localFont({
  src: "./fonts/great-vibes-400.woff2",
  weight: "400",
  style: "normal",
  variable: "--font-great-vibes",
  display: "swap",
  fallback: ["cursive"],
});

const siteUrl =
  process.env.NEXT_PUBLIC_SITE_URL ??
  "https://kintsugi-studio-web-frontend-beta.vercel.app";

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: {
    default: "Kintsugi Studio — La belleza de renacer",
    template: "%s — Kintsugi Studio",
  },
  description:
    "Estudio de belleza y transformación en Bogotá. Reserva tu cita en línea: manicura, pedicura, color, cejas y más.",
  applicationName: "Kintsugi Studio",
  icons: {
    icon: [
      { url: "/favicon.ico", sizes: "48x48" },
      { url: "/favicon.svg", type: "image/svg+xml" },
      { url: "/favicon-32x32.png", sizes: "32x32", type: "image/png" },
      { url: "/favicon-16x16.png", sizes: "16x16", type: "image/png" },
    ],
    apple: [{ url: "/apple-touch-icon.png" }],
  },
  manifest: "/site.webmanifest",
  openGraph: {
    type: "website",
    title: "Kintsugi Studio",
    description: "Es momento de reparar tus grietas para que brilles una vez más.",
    images: [{ url: "/og-image-1200x630.jpg", width: 1200, height: 630 }],
  },
  twitter: { card: "summary_large_image" },
};

export const viewport: Viewport = {
  themeColor: "#080808",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="es"
      className={`${montserrat.variable} ${cormorant.variable} ${greatVibes.variable}`}
    >
      <body className="bg-ink font-sans text-pearl antialiased">
        <noscript>
          <style>{`[data-reveal]{opacity:1!important;transform:none!important}`}</style>
        </noscript>
        {children}
        <Analytics />
      </body>
    </html>
  );
}
