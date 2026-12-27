import React from "react";
import { cookies } from "next/headers";
import { API_ORIGIN } from "@/lib/server/backend";
import PlanningTripClient, { DestinationSpot, TripItineraryData } from "./PlanningTripClient";

async function getInitialPlannerData(): Promise<{
  destinations: DestinationSpot[];
  initialItinerary: TripItineraryData | null;
}> {
  // Empty values make PlanningTripClient use its own defaults
  const fallback = { destinations: [], initialItinerary: null };
  const cookieStore = await cookies();
  const token = cookieStore.get("token")?.value || cookieStore.get("access_token")?.value;
  try {
    const res = await fetch(`${API_ORIGIN}/api/v1/planner/overview`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      cache: "no-store",
    });
    if (!res.ok) {
      console.warn(`Planner API returned status ${res.status}, using default data.`);
      return fallback;
    }

    const data = await res.json();
    return {
      destinations: data.districts ?? [],
      initialItinerary: data.itinerary ?? null,
    };
  } catch (error) {
    console.error("Could not load planner data:", error);
    return fallback;
  }
}

export default async function PlanningTripPage() {
  const { destinations, initialItinerary } = await getInitialPlannerData();

  return (
    <main className="min-h-screen bg-[#faf9f6] text-slate-800 font-sans flex flex-col justify-between">
      <PlanningTripClient initialDestinations={destinations} initialItinerary={initialItinerary} />
    </main>
  );
}