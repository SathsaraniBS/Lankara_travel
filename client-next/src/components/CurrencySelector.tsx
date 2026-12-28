"use client";

import { CURRENCIES, useCurrency, type Currency } from "@/context/CurrencyContext";

export default function CurrencySelector() {
  const { currency, setCurrency, updatedAt } = useCurrency();

  return (
    <div className="flex items-center gap-2 text-sm">
      <select
        aria-label="Currency"
        title={updatedAt ? `Rates updated ${updatedAt}` : "Rates unavailable"}
        value={currency}
        onChange={(e) => setCurrency(e.target.value as Currency)}
        className="rounded-md border border-gray-300 bg-white px-2 py-1 text-gray-900"
      >
        {CURRENCIES.map((c) => (
          <option key={c} value={c}>{c}</option>
        ))}
      </select>
      <a href="https://www.exchangerate-api.com" target="_blank" rel="noreferrer" className="hidden lg:inline text-[10px] text-white underline opacity-70">
        Rates by Exchange Rate API
      </a>
    </div>
  );
}
