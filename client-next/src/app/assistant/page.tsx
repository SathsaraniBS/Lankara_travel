"use client";

import Link from "next/link";
import { useState } from "react";
import api from "@/lib/api";
import Price from "@/components/Price";

type Item = { id: string; name: string; price_lkr: number; location?: string; rating?: number; route?: string; departs?: string };
type Plan = {
  reply: string; query: object; checked_at: string; source: string; estimate_lkr: number | null;
  days: { day: number; city: string; date: string | null; activities: string[]; hotel: string | null }[];
  hotels: Item[]; flights: Item[]; packing: string[];
};

const read = <T,>(key: string, fallback: T): T => {
  try { return JSON.parse(localStorage.getItem(key) ?? "") as T; } catch { return fallback; }
};

export default function AssistantPage() {
  const [text, setText] = useState("");
  const [chat, setChat] = useState<{ me: boolean; text: string }[]>([]);
  const [plan, setPlan] = useState<Plan | null>(null);
  const [busy, setBusy] = useState(false);
  const [confirm, setConfirm] = useState<string | null>(null);
  const [tracked, setTracked] = useState<Record<string, number>>({});

  const say = (me: boolean, t: string) => setChat((c) => [...c, { me, text: t }]);

  async function send() {
    const message = text.trim();
    if (message.length < 2 || busy) return;
    say(true, message);
    setText("");
    setBusy(true);
    try {
      // The last trip details are remembered on this device
      const { data } = await api.post<Plan>("/assistant/chat", { message, previous: read("trip_prefs", null) });
      localStorage.setItem("trip_prefs", JSON.stringify(data.query));
      setTracked(read("tracked_prices", {}));
      setPlan(data);
      say(false, data.reply);
    } catch {
      say(false, "I could not reach the server. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  function track(item: Item) {
    const next = { ...tracked, [item.id]: item.price_lkr };
    localStorage.setItem("tracked_prices", JSON.stringify(next));
    setTracked(next);
  }

  // Booking happens only after the user confirms
  async function book(flight: Item) {
    if (!localStorage.getItem("access_token")) return say(false, "Please sign in before booking.");
    setBusy(true);
    try {
      const travellers = (plan?.query as { travelers?: number })?.travelers ?? 1;
      await api.post("/bookings/", { flight_id: flight.id, passengers: travellers });
      say(false, `${flight.name} is reserved as pending. Open My Bookings to pay.`);
    } catch {
      say(false, "Booking failed. The seats or price may have changed.");
    } finally {
      setBusy(false);
      setConfirm(null);
    }
  }

  const card = "rounded-lg bg-white p-4 shadow text-gray-800";

  return (
    <div className="min-h-screen bg-emerald-50">
      <div className="bg-emerald-900 pt-28 pb-8 text-center text-white">
        <h1 className="text-3xl font-bold">AI Trip Planner</h1>
        <p className="mt-2 opacity-90">Tell me about your trip in your own words.</p>
      </div>

      <div className="mx-auto grid max-w-6xl gap-6 p-4 md:grid-cols-[2fr_3fr]">
        <section className={`${card} flex h-fit flex-col gap-3`}>
          {chat.length === 0 && <p className="text-gray-500">Try: 4 days in Kandy and Ella for 2 people, budget 100000</p>}
          {chat.map((m, i) => (
            <p key={i} className={`rounded-lg px-3 py-2 ${m.me ? "self-end bg-sky-500 text-white" : "bg-emerald-50 text-emerald-800"}`}>{m.text}</p>
          ))}
          <div className="flex gap-2">
            <input value={text} onChange={(e) => setText(e.target.value)} onKeyDown={(e) => e.key === "Enter" && send()}
              maxLength={500} placeholder="Where do you want to go?" className="min-w-0 flex-1 rounded border border-gray-300 px-3 py-2" />
            <button onClick={send} disabled={busy} className="rounded bg-sky-500 px-4 py-2 font-semibold text-white disabled:opacity-50">
              {busy ? "..." : "Send"}
            </button>
          </div>
          <Link href="/bookings" className="text-sm text-emerald-800 underline">My Bookings</Link>
        </section>

        {plan && plan.days.length > 0 && (
          <section className="flex flex-col gap-4">
            {plan.days.map((d) => (
              <div key={d.day} className={card}>
                <h3 className="font-bold text-emerald-800">Day {d.day}: {d.city} {d.date}</h3>
                <p>{d.activities.join(" • ")}</p>
                <p className="text-sm text-gray-500">Hotel: {d.hotel ?? "cannot be verified"}</p>
              </div>
            ))}
            {plan.estimate_lkr !== null && <p className="font-semibold text-emerald-800">Estimated hotel cost: <Price amount={plan.estimate_lkr} /></p>}

            <div className={card}>
              <h3 className="mb-2 font-bold">Hotels</h3>
              {plan.hotels.length === 0 && <p>No matching hotels found.</p>}
              {plan.hotels.map((h) => (
                <p key={h.id}>{h.name}, {h.location}: <Price amount={h.price_lkr} /> per night</p>
              ))}
              <Link href="/Hotels" className="text-sm text-sky-600 underline">View all hotels</Link>
            </div>

            <div className={card}>
              <h3 className="mb-2 font-bold">Colombo flights</h3>
              {plan.flights.length === 0 && <p>No upcoming flights found.</p>}
              {plan.flights.map((f) => {
                const diff = tracked[f.id] === undefined ? null : f.price_lkr - tracked[f.id];
                return (
                  <div key={f.id} className="flex flex-wrap items-center gap-2 border-b border-gray-100 py-2">
                    <span className="flex-1">{f.name} ({f.route}), {f.departs?.slice(0, 16).replace("T", " ")} UTC: <Price amount={f.price_lkr} /></span>
                    {diff === null
                      ? <button onClick={() => track(f)} className="text-sm text-sky-600 underline">Track price</button>
                      : <span className="text-sm text-gray-500">{diff === 0 ? "Price unchanged" : diff > 0 ? "Price went up" : "Price went down"}</span>}
                    <button disabled={busy} onClick={() => (confirm === f.id ? book(f) : setConfirm(f.id))}
                      className="rounded bg-emerald-800 px-3 py-1 text-sm text-white">
                      {confirm === f.id ? "Confirm booking" : "Book"}
                    </button>
                  </div>
                );
              })}
            </div>

            <div className={card}>
              <h3 className="font-bold">Packing list</h3>
              <ul className="list-disc pl-5">{plan.packing.map((p) => <li key={p}>{p}</li>)}</ul>
            </div>
            <p className="text-xs text-gray-600">
              Source: {plan.source}. Checked: {new Date(plan.checked_at).toLocaleString()}. Visa rules and opening hours
              are not verified here. Check visas at <a className="underline" href="https://eta.gov.lk" target="_blank" rel="noreferrer">eta.gov.lk</a>.
            </p>
          </section>
        )}
      </div>
    </div>
  );
}
