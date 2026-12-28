"use client";

import { useState } from "react";

// Card details are entered on PayHere's page, never on this site
export default function PayButton({ bookingId }: { bookingId: string }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function pay() {
    setBusy(true);
    setError("");
    try {
      const res = await fetch("/api/v1/payments/payhere/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ booking_id: bookingId }),
      });
      const data = await res.json();
      if (res.ok && data.fields) {
        // PayHere expects a normal form POST
        const form = document.createElement("form");
        form.method = "POST";
        form.action = data.action;
        for (const [name, value] of Object.entries<string>(data.fields)) {
          const input = document.createElement("input");
          input.type = "hidden";
          input.name = name;
          input.value = value;
          form.appendChild(input);
        }
        document.body.appendChild(form);
        return form.submit();
      }
      setError(typeof data.detail === "string" ? data.detail : "Payment could not be started.");
    } catch {
      setError("Could not reach the server.");
    }
    setBusy(false);
  }

  return (
    <>
      <button onClick={pay} disabled={busy} className="w-full rounded-xl bg-emerald-800 py-3 font-bold text-white hover:bg-emerald-900 disabled:opacity-50">
        {busy ? "Opening secure payment..." : "Pay securely with PayHere"}
      </button>
      {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
    </>
  );
}
