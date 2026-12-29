import React from "react";
import ExploreClient, {
  ExploreDestination,
  ExplorePackage,
  ExploreExperience,
} from "./ExploreClient";

const FASTAPI_URL = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000")
  .replace(/\/+$/, "")
  .replace(/\/api(\/v1)?$/, "");

async function fetchJson<T>(path: string): Promise<T[]> {
  try {
    const res = await fetch(`${FASTAPI_URL}${path}`, {
      next: { revalidate: 60 },
      headers: { Accept: "application/json" },
    });
    if (!res.ok) return [];
    const data = await res.json();
    return Array.isArray(data) ? data : data.results || [];
  } catch (error) {
    console.error(`Explore fetch error (${path}):`, error);
    return [];
  }
}

export default async function ExplorePage() {
  const [destinations, packages, experiences] = await Promise.all([
    fetchJson<ExploreDestination>("/api/explore-3d/destinations"),
    fetchJson<ExplorePackage>("/api/packages"),
    fetchJson<ExploreExperience>("/api/culture/experiences"),
  ]);

  return (
    <main className="min-h-screen bg-[#071318] text-gray-100 font-sans">
      <ExploreClient
        initialDestinations={destinations}
        initialPackages={packages}
        initialExperiences={experiences}
      />
    </main>
  );
}