"use client";

import { useCurrency, type Currency } from "@/context/CurrencyContext";

export default function Price({ amount, from = "LKR" }: { amount: number; from?: Currency }) {
  const { format } = useCurrency();
  return <span>{format(amount, from)}</span>;
}
