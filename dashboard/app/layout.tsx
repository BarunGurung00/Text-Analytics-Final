import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "News tone & the AI-chip complex",
  description: "A monitor of financial news sentiment against price, not a trading signal.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
