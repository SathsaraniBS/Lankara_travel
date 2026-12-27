"use client";

import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

export const CURRENCIES = ["LKR", "USD", "EUR", "GBP", "AUD", "INR", "JPY", "CNY"] as const;
export type Currency = (typeof CURRENCIES)[number];

type Rates = Record<Currency, number>;

interface CurrencyState {
  currency: Currency;
  setCurrency: (c: Currency) => void;
  format: (amount: number, from?: Currency) => string;
  updatedAt: string | null;
}

const CurrencyContext = createContext<CurrencyState | null>(null);

const API = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000")
  .replace(/\/+$/, "")
  .replace(/\/api$/, "");

const money = (amount: number, currency: Currency) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: currency === "LKR" || currency === "JPY" ? 0 : 2,
  }).format(amount);

export function CurrencyProvider({ children }: { children: ReactNode }) {
  const [currency, setState] = useState<Currency>("LKR");
  const [rates, setRates] = useState<Rates | null>(null);
  const [updatedAt, setUpdatedAt] = useState<string | null>(null);

  useEffect(() => {
    // Read after mount so server and client HTML match
    const saved = localStorage.getItem("currency") as Currency | null;
    if (saved && CURRENCIES.includes(saved)) setState(saved);

    fetch(`${API}/api/currency/rates`)
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((d) => {
        setRates(d.rates);
        setUpdatedAt(d.updated_at);
      })
      .catch(() => setRates(null));
  }, []);

  const setCurrency = (c: Currency) => {
    setState(c);
    localStorage.setItem("currency", c);
  };

  // `from` is the currency the amount is stored in. Without rates, show it as is.
  const format = (amount: number, from: Currency = "LKR") =>
    rates ? money((amount / rates[from]) * rates[currency], currency) : money(amount, from);

  return (
    <CurrencyContext.Provider value={{ currency, setCurrency, format, updatedAt }}>
      {children}
    </CurrencyContext.Provider>
  );
}

export function useCurrency() {
  const ctx = useContext(CurrencyContext);
  if (!ctx) throw new Error("useCurrency must be used inside CurrencyProvider");
  return ctx;
}
