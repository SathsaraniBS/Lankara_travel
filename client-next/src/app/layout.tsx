import type { Metadata } from "next";
import "./globals.css";
import { CurrencyProvider } from "@/context/CurrencyContext";
import Navbar from "@/components/layout/Navbar";

export const metadata: Metadata = {
  title: "Lankara Travel - Flights, Hotels & Packages",
  description: "Your all-in-one travel booking platform for Sri Lanka",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased">
        <CurrencyProvider>
          <Navbar />
          <main>{children}</main>
        </CurrencyProvider>
      </body>
    </html>
  );
}