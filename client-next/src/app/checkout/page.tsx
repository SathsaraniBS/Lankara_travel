import Link from "next/link";
import { requireUser } from "@/lib/server/session";
import { backendFetch, toList } from "@/lib/server/backend";
import { ApiBooking, formatMoney, toBookingView } from "@/lib/bookings";
import PayButton from "./PayButton";

interface PageProps {
  searchParams: Promise<{ [key: string]: string | string[] | undefined }>;
}

export default async function CheckoutPage({ searchParams }: PageProps) {
  const { bookingId } = await searchParams;
  const id = typeof bookingId === "string" ? bookingId : "";
  await requireUser(id ? `/checkout?bookingId=${encodeURIComponent(id)}` : "/bookings");

  // The list only contains this user's bookings, so another person's id is never shown
  const res = await backendFetch("/bookings/", { auth: true, cache: "no-store" });
  const bookings = res.ok ? toList<ApiBooking>(await res.json()) : [];
  const found = bookings.find((b) => b.id === id);
  const booking = found ? toBookingView(found) : null;

  return (
    <main className="min-h-screen bg-[#faf9f6] text-slate-800 font-sans">
      <div className="bg-emerald-900 px-6 pt-28 pb-8 text-center text-white">
        <h1 className="text-3xl font-serif font-bold">Checkout</h1>
      </div>
      <div className="mx-auto max-w-lg p-6">
        {!booking ? (
          <p className="text-center">
            {res.ok ? "Booking not found." : "Could not load your booking. Please try again."}{" "}
            <Link href="/bookings" className="underline text-emerald-800">My Bookings</Link>
          </p>
        ) : (
          <div className="space-y-2 rounded-xl bg-white p-6 shadow">
            <p className="text-xs text-gray-500">Reference {booking.reference}</p>
            <h2 className="text-xl font-bold">{booking.title}</h2>
            <p>{booking.location}</p>
            <p>{booking.dateLine}</p>
            <p>{booking.detailLine1}</p>
            <p className="border-t pt-3 text-lg font-bold text-emerald-800">Total: {formatMoney(booking.total, "lkr")}</p>
            {booking.canPay ? (
              <PayButton bookingId={booking.id} />
            ) : (
              <p className="text-gray-500">This booking cannot be paid.</p>
            )}
          </div>
        )}
      </div>
    </main>
  );
}
