"use client";

import React, { useMemo, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import {
  Search,
  MapPin,
  Compass,
  Building2,
  Package,
  Plane,
  BookOpen,
  Landmark,
  Clock,
  ArrowRight,
  Heart,
  Sparkles,
  Box,
} from "lucide-react";

export interface ExploreDestination {
  id: string;
  slug?: string;
  name: string;
  province: string;
  temp?: string;
  season?: string;
  description?: string;
  highlights?: string[];
  image?: string;
}

export interface ExplorePackage {
  id: string;
  title: string;
  destination: string;
  duration_days: number;
  badge?: string;
  category: string;
  image_url: string;
  description: string;
  price_per_person: number;
}

export interface ExploreExperience {
  id: string;
  title: string;
  category_slug: string;
  location: string;
  duration: string;
  price: string;
  image: string;
}

interface ExploreClientProps {
  initialDestinations: ExploreDestination[];
  initialPackages: ExplorePackage[];
  initialExperiences: ExploreExperience[];
}

const FALLBACK_DESTINATIONS: ExploreDestination[] = [
  {
    id: "sigiriya",
    name: "Sigiriya Rock Fortress",
    province: "Central Province",
    temp: "29°C",
    season: "Jan – April",
    description: "Ancient palace and fortress complex rising nearly 200m high.",
    image: "/images/sigiriya.jpg",
  },
  {
    id: "ella",
    name: "Ella Nine Arch Bridge",
    province: "Uva Province",
    temp: "22°C",
    season: "Year Round",
    description: "Misty tea estates, scenic hikes, and iconic railway views.",
    image: "/images/ella.jpg",
  },
  {
    id: "galle",
    name: "Galle Dutch Fort",
    province: "Southern Province",
    temp: "30°C",
    season: "Nov – April",
    description: "UNESCO heritage ramparts, colonial streets, and coastal sunsets.",
    image: "/images/unawatuna.jpg",
  },
  {
    id: "kandy",
    name: "Kandy Sacred City",
    province: "Central Province",
    temp: "25°C",
    season: "Dec – April",
    description: "Cultural capital home to the Temple of the Sacred Tooth Relic.",
    image: "/images/Kandy.jpg",
  },
];

const FALLBACK_PACKAGES: ExplorePackage[] = [
  {
    id: "7-days-beach-bliss",
    title: "7 Days Beach Bliss",
    destination: "Colombo | Bentota | Galle",
    duration_days: 7,
    badge: "Popular",
    category: "Beach",
    image_url: "/images/unawatuna.jpg",
    description: "Relax on golden beaches and enjoy the coastal charm of Sri Lanka.",
    price_per_person: 950,
  },
  {
    id: "5-days-cultural-discovery",
    title: "5 Days Cultural Discovery",
    destination: "Colombo | Kandy | Sigiriya",
    duration_days: 5,
    badge: "Cultural",
    category: "Cultural",
    image_url: "/images/sigiriya.jpg",
    description: "Explore ancient cities, sacred temples, and heritage sites.",
    price_per_person: 780,
  },
  {
    id: "8-days-hill-country-escape",
    title: "8 Days Hill Country Escape",
    destination: "Kandy | Nuwara Eliya | Ella",
    duration_days: 8,
    badge: "Adventure",
    category: "Adventure",
    image_url: "/images/ella.jpg",
    description: "Wind through misty mountains and scenic tea estates.",
    price_per_person: 1120,
  },
];

const FALLBACK_EXPERIENCES: ExploreExperience[] = [
  {
    id: "1",
    title: "Cultural Triangle Tour",
    category_slug: "heritage",
    location: "Anuradhapura • Polonnaruwa",
    duration: "Full day",
    price: "From $55/day",
    image: "/images/anuradhapura.jpg",
  },
  {
    id: "2",
    title: "Traditional Kandyan Dance",
    category_slug: "arts",
    location: "Kandy",
    duration: "2 hours",
    price: "From $25",
    image: "/images/art&culture.jpg",
  },
];

const CATEGORIES = [
  "All",
  "Beaches",
  "Hill Country",
  "Culture & Heritage",
  "Wildlife",
  "Adventure",
];

const HUB_LINKS = [
  {
    title: "Hotels",
    desc: "Boutique stays & beach resorts",
    href: "/hotels",
    icon: Building2,
    color: "text-amber-400 bg-amber-950/50 border-amber-800/50",
  },
  {
    title: "Holiday Packages",
    desc: "Curated multi-day itineraries",
    href: "/holiday-packages",
    icon: Package,
    color: "text-emerald-400 bg-emerald-950/50 border-emerald-800/50",
  },
  {
    title: "Art & Culture",
    desc: "Temples, festivals & heritage",
    href: "/ArtandCulture",
    icon: Landmark,
    color: "text-rose-400 bg-rose-950/50 border-rose-800/50",
  },
  {
    title: "Flights",
    desc: "Compare routes & fares",
    href: "/flights",
    icon: Plane,
    color: "text-sky-400 bg-sky-950/50 border-sky-800/50",
  },
  {
    title: "Travel Guides",
    desc: "Itineraries & local tips",
    href: "/article",
    icon: BookOpen,
    color: "text-violet-400 bg-violet-950/50 border-violet-800/50",
  },
];

function getDestinationImage(dest: ExploreDestination): string {
  if (dest.image) return dest.image;
  const key = (dest.slug || dest.name).toLowerCase();
  if (key.includes("sigiriya")) return "/images/sigiriya.jpg";
  if (key.includes("ella")) return "/images/ella.jpg";
  if (key.includes("galle")) return "/images/unawatuna.jpg";
  if (key.includes("kandy")) return "/images/Kandy.jpg";
  return "/images/colombo.jpg";
}

export default function ExploreClient({
  initialDestinations,
  initialPackages,
  initialExperiences,
}: ExploreClientProps) {
  const destinations =
    initialDestinations.length > 0 ? initialDestinations : FALLBACK_DESTINATIONS;
  const packages =
    initialPackages.length > 0 ? initialPackages : FALLBACK_PACKAGES;
  const experiences =
    initialExperiences.length > 0 ? initialExperiences : FALLBACK_EXPERIENCES;

  const [query, setQuery] = useState("");
  const [activeCategory, setActiveCategory] = useState("All");
  const [favorites, setFavorites] = useState<string[]>([]);

  const toggleFavorite = (id: string) => {
    setFavorites((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const filteredDestinations = useMemo(() => {
    const q = query.trim().toLowerCase();
    return destinations.filter((d) => {
      const matchesQuery =
        !q ||
        d.name.toLowerCase().includes(q) ||
        d.province.toLowerCase().includes(q) ||
        (d.description || "").toLowerCase().includes(q);
      if (!matchesQuery) return false;
      if (activeCategory === "All") return true;

      const text = `${d.name} ${d.province} ${d.description || ""}`.toLowerCase();
      if (activeCategory === "Beaches") return text.includes("galle") || text.includes("coast") || text.includes("beach") || text.includes("south");
      if (activeCategory === "Hill Country") return text.includes("ella") || text.includes("uva") || text.includes("tea") || text.includes("hill");
      if (activeCategory === "Culture & Heritage") return text.includes("sigiriya") || text.includes("kandy") || text.includes("fort") || text.includes("temple") || text.includes("ancient");
      if (activeCategory === "Wildlife") return text.includes("yala") || text.includes("wildlife") || text.includes("safari");
      if (activeCategory === "Adventure") return text.includes("hike") || text.includes("ella") || text.includes("rock") || text.includes("trek");
      return true;
    });
  }, [destinations, query, activeCategory]);

  return (
    <div className="max-w-7xl mx-auto px-6 py-10 space-y-12">
      {/* 1. Hero & Search */}
      <section className="relative rounded-3xl overflow-hidden bg-slate-900 border border-zinc-800 p-8 sm:p-12">
        <Image
          src="/images/sigiriya.jpg"
          alt="Explore Sri Lanka"
          fill
          priority
          className="object-cover opacity-35"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-[#071318] via-[#071318]/75 to-transparent" />

        <div className="relative z-10 max-w-2xl space-y-4">
          <div className="flex items-center justify-between gap-4">
            <span className="inline-flex items-center gap-1.5 text-amber-400 text-xs font-bold uppercase tracking-widest">
              <Compass size={14} /> Explore Sri Lanka
            </span>
          </div>
          <h1 className="text-3xl sm:text-5xl font-serif font-bold text-white leading-tight">
            Discover Destinations, Culture & Journeys
          </h1>
          <p className="text-xs sm:text-sm text-zinc-300 leading-relaxed">
            Search iconic landmarks, jump into interactive 3D previews, or browse curated packages and cultural experiences across the island.
          </p>

          <div className="flex items-center bg-[#0e1f28]/90 backdrop-blur-md border border-zinc-700 rounded-2xl px-4 py-3 max-w-xl">
            <Search className="w-4 h-4 text-zinc-400 mr-3 shrink-0" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search destinations, provinces (e.g. Sigiriya, Ella, Galle)..."
              className="w-full bg-transparent text-xs sm:text-sm text-white placeholder-zinc-400 focus:outline-none"
            />
          </div>

          <div className="flex flex-wrap gap-2 pt-2">
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                onClick={() => setActiveCategory(cat)}
                className={`px-3.5 py-1.5 rounded-full text-xs font-semibold transition cursor-pointer border ${
                  activeCategory === cat
                    ? "bg-emerald-600 text-white border-emerald-500"
                    : "bg-[#0e1f28]/80 text-zinc-300 border-zinc-700 hover:border-emerald-500/60"
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* 2. Featured 3D Explorer Banner */}
      <section className="bg-gradient-to-r from-[#0e2620] via-[#0e1f28] to-[#0b1920] border border-emerald-800/50 rounded-3xl p-6 sm:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
        <div className="space-y-2 max-w-xl">
          <span className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-emerald-400">
            <Box size={14} /> Interactive Experience
          </span>
          <h2 className="text-2xl font-serif font-bold text-white">
            Preview Sri Lanka in 3D Before You Go
          </h2>
          <p className="text-xs text-zinc-300">
            Rotate the interactive 3D island, switch daylight/sunset/night lighting, and explore key landmarks with live highlights.
          </p>
        </div>

        <Link
          href="/explore-3d"
          className="inline-flex items-center gap-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold px-5 py-3 rounded-xl transition shrink-0"
        >
          Launch 3D Explorer <ArrowRight size={14} />
        </Link>
      </section>

      {/* 3. Browse by Category Hub */}
      <section className="space-y-4">
        <h2 className="text-xl font-serif font-bold text-white">Browse by Category</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
          {HUB_LINKS.map((item) => {
            const Icon = item.icon;
            return (
              <Link
                key={item.title}
                href={item.href}
                className="bg-[#0e1f28] hover:bg-[#122732] border border-zinc-800 hover:border-emerald-700/70 rounded-2xl p-4 transition group space-y-3"
              >
                <div className={`w-10 h-10 rounded-xl border flex items-center justify-center ${item.color}`}>
                  <Icon size={18} />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-white group-hover:text-emerald-400 transition">
                    {item.title}
                  </h3>
                  <p className="text-[11px] text-zinc-400 mt-0.5">{item.desc}</p>
                </div>
              </Link>
            );
          })}
        </div>
      </section>

      {/* 4. Popular Destinations Grid */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-serif font-bold text-white">Popular Destinations</h2>
            <p className="text-xs text-zinc-400">
              Showing {filteredDestinations.length} destination{filteredDestinations.length === 1 ? "" : "s"}
            </p>
          </div>
          <Link href="/dashboard" className="text-xs text-emerald-400 hover:underline">
            ← Back to Dashboard
          </Link>
        </div>

        {filteredDestinations.length === 0 ? (
          <div className="bg-[#0e1f28] border border-zinc-800 rounded-2xl p-10 text-center text-xs text-zinc-400">
            No destinations match your search. Try clearing the filter.
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {filteredDestinations.map((dest) => {
              const img = getDestinationImage(dest);
              const isFav = favorites.includes(dest.id);
              return (
                <div
                  key={dest.id}
                  className="bg-[#0e1f28] border border-zinc-800 rounded-2xl overflow-hidden flex flex-col justify-between group"
                >
                  <div>
                    <div className="relative h-44 w-full overflow-hidden">
                      <Image
                        src={img}
                        alt={dest.name}
                        fill
                        sizes="(max-width: 640px) 100vw, 25vw"
                        className="object-cover group-hover:scale-105 transition duration-500"
                      />
                      <button
                        onClick={() => toggleFavorite(dest.id)}
                        aria-label="Save destination"
                        className="absolute top-3 right-3 p-1.5 rounded-full bg-black/50 backdrop-blur-md text-white hover:text-rose-400 transition cursor-pointer"
                      >
                        <Heart size={14} className={isFav ? "fill-rose-500 text-rose-500" : ""} />
                      </button>
                      {dest.temp && (
                        <span className="absolute bottom-3 left-3 bg-black/60 backdrop-blur-md text-amber-300 text-[10px] font-bold px-2.5 py-0.5 rounded-full">
                          {dest.temp}
                        </span>
                      )}
                    </div>

                    <div className="p-4 space-y-2">
                      <h3 className="text-sm font-bold text-white">{dest.name}</h3>
                      <p className="text-[11px] text-emerald-400 flex items-center gap-1">
                        <MapPin size={12} /> {dest.province}
                      </p>
                      {dest.description && (
                        <p className="text-xs text-zinc-400 line-clamp-2">{dest.description}</p>
                      )}
                    </div>
                  </div>

                  <div className="p-4 pt-0">
                    <Link
                      href={`/planning-a-trip?destination=${encodeURIComponent(dest.name)}`}
                      className="w-full inline-flex items-center justify-center gap-1.5 bg-[#11242f] hover:bg-emerald-700 border border-zinc-700 hover:border-emerald-600 text-white text-xs font-semibold py-2 rounded-xl transition"
                    >
                      Plan Trip <ArrowRight size={13} />
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* 5. Curated Holiday Packages & Cultural Experiences */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-8 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-serif font-bold text-white">Top Holiday Packages</h2>
            <Link href="/holiday-packages" className="text-xs text-emerald-400 hover:underline">
              View All →
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {packages.slice(0, 3).map((pkg) => (
              <div
                key={pkg.id}
                className="bg-[#0e1f28] border border-zinc-800 rounded-2xl overflow-hidden flex flex-col justify-between"
              >
                <div>
                  <div className="relative h-32 w-full">
                    <Image
                      src={pkg.image_url || "/images/unawatuna.jpg"}
                      alt={pkg.title}
                      fill
                      sizes="(max-width: 640px) 100vw, 25vw"
                      className="object-cover"
                    />
                    {pkg.badge && (
                      <span className="absolute top-2 left-2 bg-emerald-700 text-white text-[10px] font-bold px-2 py-0.5 rounded">
                        {pkg.badge}
                      </span>
                    )}
                  </div>
                  <div className="p-3 space-y-1">
                    <h3 className="text-xs font-bold text-white line-clamp-1">{pkg.title}</h3>
                    <p className="text-[10px] text-zinc-400 line-clamp-1">{pkg.destination}</p>
                  </div>
                </div>
                <div className="p-3 pt-0 flex items-center justify-between border-t border-zinc-800/80 mt-2">
                  <span className="text-xs font-bold text-amber-400">
                    ${pkg.price_per_person}
                  </span>
                  <Link
                    href={`/holiday-packages/${pkg.id}`}
                    className="text-[11px] font-semibold text-emerald-400 hover:underline"
                  >
                    Details →
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="lg:col-span-4 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-serif font-bold text-white">Cultural Experiences</h2>
            <Link href="/ArtandCulture" className="text-xs text-emerald-400 hover:underline">
              View All →
            </Link>
          </div>

          <div className="space-y-3">
            {experiences.slice(0, 3).map((exp) => (
              <Link
                key={exp.id}
                href="/ArtandCulture"
                className="flex items-center gap-3 bg-[#0e1f28] hover:bg-[#122732] border border-zinc-800 rounded-2xl p-3 transition"
              >
                <div className="relative w-16 h-16 rounded-xl overflow-hidden shrink-0">
                  <Image
                    src={exp.image || "/images/art&culture.jpg"}
                    alt={exp.title}
                    fill
                    sizes="64px"
                    className="object-cover"
                  />
                </div>
                <div className="flex-1 min-w-0 space-y-0.5">
                  <h3 className="text-xs font-bold text-white truncate">{exp.title}</h3>
                  <p className="text-[10px] text-zinc-400 truncate">{exp.location}</p>
                  <div className="flex items-center justify-between text-[10px] pt-1">
                    <span className="text-zinc-400 flex items-center gap-1">
                      <Clock size={10} /> {exp.duration}
                    </span>
                    <span className="text-emerald-400 font-bold">{exp.price}</span>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* 6. Bottom CTA */}
      <section className="relative rounded-3xl overflow-hidden bg-slate-900 border border-zinc-800 p-8 flex flex-col sm:flex-row items-center justify-between gap-6">
        <Image
          src="/images/ella.jpg"
          alt="Plan your Sri Lanka trip"
          fill
          className="object-cover opacity-25"
        />
        <div className="relative z-10 space-y-1">
          <span className="inline-flex items-center gap-1 text-[11px] text-amber-400 font-bold uppercase tracking-wider">
            <Sparkles size={13} /> Custom Itinerary
          </span>
          <h3 className="text-2xl font-serif font-bold text-white">
            Build Your Custom Sri Lanka Itinerary
          </h3>
          <p className="text-xs text-zinc-300">
            Pick your favorite stops and let our trip planner organize your days effortlessly.
          </p>
        </div>

        <Link
          href="/planning-a-trip"
          className="relative z-10 bg-amber-400 hover:bg-amber-500 text-slate-900 text-xs font-bold px-6 py-3 rounded-xl transition shrink-0"
        >
          Open Trip Planner →
        </Link>
      </section>
    </div>
  );
}