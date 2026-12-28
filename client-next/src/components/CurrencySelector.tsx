"use client";

import { CURRENCIES, useCurrency, type Currency } from "@/context/CurrencyContext";

export default function CurrencySelector() {
  const { currency, setCurrency, updatedAt } = useCurrency();

  return (
    <div className="flex flex-col items-center text-sm">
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
      <a href="https://www.exchangerate-api.com" target="_blank" rel="noreferrer" className="whitespace-nowrap text-[9px] text-white underline opacity-70">
        Rates by ExchangeRate-API
      </a>
    </div>
  );
}
