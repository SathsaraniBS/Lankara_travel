"use client";

import React, { useState, useMemo } from "react";
import Image from "next/image";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import {
  MapPin,
  Star,
  Search,
  Calendar,
  Users,
  Award,
  ShieldCheck,
  CheckCircle2,
  Headphones,
  SlidersHorizontal,
  Wifi,
  Waves,
  Sparkles,
  Utensils,
  Trees,
  Landmark,
  Heart,
} from "lucide-react";

export interface HotelItem {
  id: string;
  badge: string;
  categoryTag: string;
  title: string;
  rating: number;
  reviews_count: number;
  location: string;
  distance_from_colombo: string;
  amenities: string[];
  description: string;
  price_lkr: number;
  main_image: string;
  gallery: string[];
  stars: number;
  type: string;
}

interface HotelsClientProps {
  initialHotels: HotelItem[];
}

// A date this many days from today, as YYYY-MM-DD
const daysFromNow = (days: number) =>
  new Date(Date.now() + days * 86_400_000).toISOString().slice(0, 10);

export default function HotelsClient({ initialHotels }: HotelsClientProps) {
  const router = useRouter();
  const searchParams = useSearchParams();

  const hotelsList = useMemo(
    () => (Array.isArray(initialHotels) ? initialHotels : []),
    [initialHotels]
  );

  const [destination, setDestination] = useState(
    searchParams.get("destination") || ""
  );
  const [checkIn, setCheckIn] = useState(
    searchParams.get("checkIn") || daysFromNow(30)
  );
  const [checkOut, setCheckOut] = useState(
    searchParams.get("checkOut") || daysFromNow(34)
  );
  const [guests, setGuests] = useState(
    searchParams.get("guests") || "2 Adults, 0 Children"
  );

  // Applied search query (updated when submitting the search bar)
  const [appliedDestination, setAppliedDestination] = useState(
    searchParams.get("destination") || ""
  );

  const [maxPrice, setMaxPrice] = useState<number>(100000);
  const [selectedStars, setSelectedStars] = useState<number[]>([]);
  const [selectedTypes, setSelectedTypes] = useState<string[]>([]);
  const [selectedFacilities, setSelectedFacilities] = useState<string[]>([]);
  const [sortBy, setSortBy] = useState("Recommended");

  const [favorites, setFavorites] = useState<string[]>([]);
  const [selectedImageMap, setSelectedImageMap] = useState<Record<string, string>>({});

  const toggleFavorite = (id: string) => {
    setFavorites((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const toggleStar = (star: number) => {
    setSelectedStars((prev) =>
      prev.includes(star) ? prev.filter((s) => s !== star) : [...prev, star]
    );
  };

  const toggleType = (type: string) => {
    setSelectedTypes((prev) =>
      prev.includes(type) ? prev.filter((t) => t !== type) : [...prev, type]
    );
  };

  const toggleFacility = (facility: string) => {
    setSelectedFacilities((prev) =>
      prev.includes(facility) ? prev.filter((f) => f !== facility) : [...prev, facility]
    );
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = destination.trim();
    setAppliedDestination(trimmed);

    const params = new URLSearchParams();
    if (trimmed && trimmed.toLowerCase() !== "all destinations") {
      params.set("destination", trimmed);
    }
    if (checkIn) params.set("checkIn", checkIn);
    if (checkOut) params.set("checkOut", checkOut);
    if (guests) params.set("guests", guests);
    if (maxPrice < 100000) params.set("max_price", String(maxPrice));

    const qs = params.toString();
    router.replace(qs ? `/hotels?${qs}` : "/hotels", { scroll: false });
  };

  const clearAllFilters = () => {
    setDestination("");
    setAppliedDestination("");
    setCheckIn(daysFromNow(30));
    setCheckOut(daysFromNow(34));
    setGuests("2 Adults, 0 Children");
    setMaxPrice(100000);
    setSelectedStars([]);
    setSelectedTypes([]);
    setSelectedFacilities([]);
    setSortBy("Recommended");
    router.replace("/hotels", { scroll: false });
  };

  const starCounts = useMemo(() => {
    const counts: Record<number, number> = { 5: 0, 4: 0, 3: 0, 2: 0, 1: 0 };
    for (const h of hotelsList) {
      if (counts[h.stars] !== undefined) counts[h.stars] += 1;
    }
    return counts;
  }, [hotelsList]);

  const typeCounts = useMemo(() => {
    const counts: Record<string, number> = {};
    for (const h of hotelsList) {
      counts[h.type] = (counts[h.type] || 0) + 1;
    }
    return counts;
  }, [hotelsList]);

  const filteredHotels = useMemo(() => {
    const q = appliedDestination.trim().toLowerCase();
    const ignoreDest = !q || q === "all destinations";

    const list = hotelsList.filter((hotel) => {
      if (!ignoreDest) {
        const matchesDest =
          (hotel.location || "").toLowerCase().includes(q) ||
          (hotel.title || "").toLowerCase().includes(q) ||
          (hotel.description || "").toLowerCase().includes(q);
        if (!matchesDest) return false;
      }

      if (maxPrice < 100000 && (hotel.price_lkr || 0) > maxPrice) return false;
      if (selectedStars.length > 0 && !selectedStars.includes(hotel.stars)) return false;
      if (selectedTypes.length > 0 && !selectedTypes.includes(hotel.type)) return false;

      const amenities = Array.isArray(hotel.amenities) ? hotel.amenities : [];
      if (
        selectedFacilities.length > 0 &&
        !selectedFacilities.every((f) =>
          amenities.some((a) => a.toLowerCase() === f.toLowerCase())
        )
      ) {
        return false;
      }

      return true;
    });

    const sorted = [...list];
    if (sortBy === "PriceLowToHigh") {
      sorted.sort((a, b) => (a.price_lkr || 0) - (b.price_lkr || 0));
    } else if (sortBy === "PriceHighToLow") {
      sorted.sort((a, b) => (b.price_lkr || 0) - (a.price_lkr || 0));
    } else if (sortBy === "TopRated") {
      sorted.sort((a, b) => (b.rating || 0) - (a.rating || 0));
    }
    return sorted;
  }, [
    hotelsList,
    appliedDestination,
    maxPrice,
    selectedStars,
    selectedTypes,
    selectedFacilities,
    sortBy,
  ]);

  const bookingQuery = useMemo(() => {
    const params = new URLSearchParams();
    if (checkIn) params.set("checkIn", checkIn);
    if (checkOut) params.set("checkOut", checkOut);
    if (guests) params.set("guests", guests);
    return params.toString();
  }, [checkIn, checkOut, guests]);

  return (
    <div className="w-full">
      {/* 1. HERO HEADER */}
      <section className="relative w-full h-[320px] sm:h-[360px] bg-slate-900 overflow-hidden">
        <Image
          src="/images/unawatuna.jpg"
          alt="Hotels Banner"
          fill
          className="object-cover opacity-45"
          priority
        />
        <div className="absolute inset-0 bg-gradient-to-r from-black/80 via-black/40 to-transparent" />

        <div className="relative z-10 max-w-7xl mx-auto h-full px-6 flex flex-col justify-center">
          <div className="flex items-center justify-between">
            <div className="max-w-xl space-y-2">
              <span className="text-amber-400 text-xs font-bold uppercase tracking-widest flex items-center gap-1.5">
                HOTELS
              </span>
              <h1 className="text-3xl sm:text-4xl md:text-5xl font-serif font-bold text-white leading-tight">
                Find Your Perfect Stay in Sri Lanka
              </h1>
              <p className="text-gray-200 text-xs sm:text-sm font-light leading-relaxed">
                From luxury resorts to cozy boutique hotels, discover the best places to stay across the island.
              </p>

              <div className="flex flex-wrap gap-4 pt-3 text-[11px] font-semibold text-white">
                <span className="flex items-center gap-1">
                  <Award size={14} className="text-amber-400" /> Top Rated Hotels
                </span>
                <span className="flex items-center gap-1">
                  <ShieldCheck size={14} className="text-amber-400" /> Best Price Guarantee
                </span>
                <span className="flex items-center gap-1">
                  <CheckCircle2 size={14} className="text-amber-400" /> Verified Properties
                </span>
                <span className="flex items-center gap-1">
                  <Headphones size={14} className="text-amber-400" /> 24/7 Support
                </span>
              </div>
            </div>

            <div className="hidden md:block text-right text-amber-300 font-serif italic text-lg leading-snug">
              <p>Stay closer</p>
              <p>to what you love</p>
            </div>
          </div>
        </div>
      </section>

      {/* 2. SEARCH BAR */}
      <div className="max-w-7xl mx-auto px-6 -mt-8 relative z-20">
        <form
          onSubmit={handleSearchSubmit}
          className="bg-white rounded-2xl shadow-xl border border-gray-100 p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-12 gap-3 items-center"
        >
          <div className="lg:col-span-3 bg-gray-50 p-2.5 rounded-xl border border-gray-100">
            <label
              htmlFor="hotel-destination"
              className="text-[10px] text-gray-400 font-bold uppercase block"
            >
              Destination
            </label>
            <div className="flex items-center gap-2 mt-0.5">
              <MapPin size={14} className="text-emerald-800 shrink-0" />
              <input
                id="hotel-destination"
                type="text"
                list="sri-lanka-destinations"
                value={destination}
                onChange={(e) => {
                  const val = e.target.value;
                  setDestination(val);
                  if (val.trim() === "") setAppliedDestination("");
                }}
                placeholder="City or hotel (e.g. Ella, Galle)"
                className="w-full bg-transparent text-xs font-bold text-gray-800 focus:outline-none placeholder:font-normal placeholder:text-gray-400"
              />
              <datalist id="sri-lanka-destinations">
                <option value="Colombo" />
                <option value="Negombo" />
                <option value="Kandy" />
                <option value="Ella" />
                <option value="Galle" />
                <option value="Bentota" />
                <option value="Sigiriya" />
              </datalist>
            </div>
          </div>

          <div className="lg:col-span-3 bg-gray-50 p-2.5 rounded-xl border border-gray-100">
            <label
              htmlFor="hotel-checkin"
              className="text-[10px] text-gray-400 font-bold uppercase block"
            >
              Check In
            </label>
            <div className="flex items-center gap-2 mt-0.5">
              <Calendar size={14} className="text-gray-400 shrink-0" />
              <input
                id="hotel-checkin"
                type="date"
                value={checkIn}
                onChange={(e) => setCheckIn(e.target.value)}
                className="w-full bg-transparent text-xs font-bold text-gray-800 focus:outline-none"
              />
            </div>
          </div>

          <div className="lg:col-span-3 bg-gray-50 p-2.5 rounded-xl border border-gray-100">
            <label
              htmlFor="hotel-checkout"
              className="text-[10px] text-gray-400 font-bold uppercase block"
            >
              Check Out
            </label>
            <div className="flex items-center gap-2 mt-0.5">
              <Calendar size={14} className="text-gray-400 shrink-0" />
              <input
                id="hotel-checkout"
                type="date"
                value={checkOut}
                onChange={(e) => setCheckOut(e.target.value)}
                className="w-full bg-transparent text-xs font-bold text-gray-800 focus:outline-none"
              />
            </div>
          </div>

          <div className="lg:col-span-2 bg-gray-50 p-2.5 rounded-xl border border-gray-100">
            <label
              htmlFor="hotel-guests"
              className="text-[10px] text-gray-400 font-bold uppercase block"
            >
              Guests
            </label>
            <div className="flex items-center gap-2 mt-0.5">
              <Users size={14} className="text-gray-400 shrink-0" />
              <select
                id="hotel-guests"
                value={guests}
                onChange={(e) => setGuests(e.target.value)}
                className="w-full bg-transparent text-xs font-bold text-gray-800 focus:outline-none cursor-pointer"
              >
                <option value="1 Adult, 0 Children">1 Adult, 0 Children</option>
                <option value="2 Adults, 0 Children">2 Adults, 0 Children</option>
                <option value="2 Adults, 1 Child">2 Adults, 1 Child</option>
                <option value="2 Adults, 2 Children">2 Adults, 2 Children</option>
                <option value="4 Adults, 0 Children">4 Adults, 0 Children</option>
              </select>
            </div>
          </div>

          <div className="lg:col-span-1">
            <button
              type="submit"
              aria-label="Search hotels"
              className="w-full h-full min-h-[48px] bg-emerald-800 hover:bg-emerald-900 text-white rounded-xl font-bold text-xs flex items-center justify-center gap-1 transition cursor-pointer shadow"
            >
              <Search size={15} />
            </button>
          </div>
        </form>
      </div>

      {/* 3. MAIN SECTION */}
      <main className="max-w-7xl mx-auto px-6 py-10">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* LEFT: HOTEL CARDS LIST */}
          <div className="lg:col-span-8 space-y-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-xl font-serif font-bold text-gray-900">
                  {appliedDestination
                    ? `Hotels in "${appliedDestination}"`
                    : "Popular Hotels"}
                </h2>
                <p className="text-xs text-gray-500">
                  Showing {filteredHotels.length} of {hotelsList.length} stays
                </p>
              </div>

              <div className="flex items-center gap-2 text-xs">
                <span className="text-gray-400 font-medium">Sort by:</span>
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                  className="bg-white border border-gray-200 rounded-xl px-3 py-1.5 font-bold text-gray-800 focus:outline-none cursor-pointer"
                >
                  <option value="Recommended">Recommended</option>
                  <option value="PriceLowToHigh">Price: Low to High</option>
                  <option value="PriceHighToLow">Price: High to Low</option>
                  <option value="TopRated">Top Rated</option>
                </select>
              </div>
            </div>

            {filteredHotels.length === 0 ? (
              <div className="p-12 text-center bg-white rounded-2xl border border-gray-100 space-y-3">
                <p className="text-sm font-semibold text-gray-600">
                  No hotels match your search or filters.
                </p>
                <button
                  type="button"
                  onClick={clearAllFilters}
                  className="px-4 py-2 bg-emerald-800 hover:bg-emerald-900 text-white text-xs font-bold rounded-xl transition cursor-pointer"
                >
                  Reset Search & Filters
                </button>
              </div>
            ) : (
              <div className="space-y-6">
                {filteredHotels.map((hotel) => {
                  const currentImage =
                    selectedImageMap[hotel.id] ||
                    hotel.main_image ||
                    "/images/unawatuna.jpg";
                  const amenities = Array.isArray(hotel.amenities)
                    ? hotel.amenities
                    : [];
                  const gallery = Array.isArray(hotel.gallery)
                    ? hotel.gallery
                    : [];
                  const isFav = favorites.includes(hotel.id);

                  return (
                    <div
                      key={hotel.id}
                      className="bg-white rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition overflow-hidden p-4 space-y-4"
                    >
                      <div className="grid grid-cols-1 sm:grid-cols-12 gap-4">
                        <div className="sm:col-span-4 relative h-52 sm:h-auto rounded-xl overflow-hidden group">
                          <Image
                            src={currentImage}
                            alt={hotel.title || "Hotel"}
                            unoptimized
                            fill
                            className="object-cover transition duration-300 group-hover:scale-105"
                          />
                          <span className="absolute top-3 left-3 bg-slate-900/80 backdrop-blur-md text-white text-[10px] font-bold px-2.5 py-1 rounded-md">
                            {hotel.badge}
                          </span>
                          <button
                            type="button"
                            onClick={() => toggleFavorite(hotel.id)}
                            aria-label="Save hotel"
                            className="absolute top-3 right-3 p-1.5 bg-white/80 hover:bg-white rounded-full text-gray-600 transition cursor-pointer"
                          >
                            <Heart
                              size={14}
                              className={
                                isFav ? "fill-rose-500 text-rose-500" : ""
                              }
                            />
                          </button>
                        </div>

                        <div className="sm:col-span-8 flex flex-col justify-between space-y-3">
                          <div>
                            <div className="flex items-start justify-between gap-2">
                              <div>
                                <h3 className="text-base font-bold text-gray-900">
                                  {hotel.title}
                                </h3>
                                <div className="flex items-center gap-1.5 text-xs text-amber-500 font-bold mt-0.5">
                                  <div className="flex">
                                    {[...Array(5)].map((_, i) => (
                                      <Star
                                        key={i}
                                        size={12}
                                        className={
                                          i < hotel.stars
                                            ? "fill-amber-400 text-amber-400"
                                            : "text-gray-200"
                                        }
                                      />
                                    ))}
                                  </div>
                                  <span>{hotel.rating}</span>
                                  <span className="text-gray-400 font-normal">
                                    ({(hotel.reviews_count ?? 0).toLocaleString()}{" "}
                                    reviews)
                                  </span>
                                </div>
                              </div>

                              <span className="bg-emerald-50 text-emerald-800 text-[10px] font-bold px-2.5 py-1 rounded-full">
                                {hotel.categoryTag}
                              </span>
                            </div>

                            <p className="text-xs text-gray-500 flex items-center gap-1 mt-2">
                              <MapPin
                                size={12}
                                className="text-emerald-800 shrink-0"
                              />
                              <span>{hotel.location}</span>
                              <span className="text-gray-300">-</span>
                              <span>{hotel.distance_from_colombo}</span>
                            </p>

                            <div className="flex flex-wrap gap-2 mt-2">
                              {amenities.map((amenity) => (
                                <span
                                  key={amenity}
                                  className="text-[10px] font-semibold text-gray-600 bg-gray-50 border border-gray-100 px-2 py-0.5 rounded-md flex items-center gap-1"
                                >
                                  {amenity === "Beachfront" && (
                                    <Waves
                                      size={10}
                                      className="text-emerald-800"
                                    />
                                  )}
                                  {amenity === "Free WiFi" && (
                                    <Wifi
                                      size={10}
                                      className="text-emerald-800"
                                    />
                                  )}
                                  {amenity === "Spa" && (
                                    <Sparkles
                                      size={10}
                                      className="text-emerald-800"
                                    />
                                  )}
                                  {amenity === "Restaurant" && (
                                    <Utensils
                                      size={10}
                                      className="text-emerald-800"
                                    />
                                  )}
                                  {amenity === "Mountain View" && (
                                    <Trees
                                      size={10}
                                      className="text-emerald-800"
                                    />
                                  )}
                                  {amenity === "Historic" && (
                                    <Landmark
                                      size={10}
                                      className="text-emerald-800"
                                    />
                                  )}
                                  {amenity}
                                </span>
                              ))}
                            </div>

                            <p className="text-xs text-gray-600 mt-2 line-clamp-2 leading-relaxed">
                              {hotel.description}
                            </p>
                          </div>

                          <div className="flex items-center justify-between border-t border-gray-100 pt-3">
                            <div>
                              <span className="text-base font-bold text-gray-900">
                                LKR {(hotel.price_lkr || 0).toLocaleString()}
                              </span>
                              <span className="text-[10px] text-gray-400 block">
                                per night
                              </span>
                            </div>

                            <Link
                              href={`/checkout?bookingId=${hotel.id}&${bookingQuery}`}
                              className="px-4 py-2 bg-emerald-800 hover:bg-emerald-900 text-white font-bold text-xs rounded-xl transition cursor-pointer flex items-center gap-1"
                            >
                              View Details -&gt;
                            </Link>
                          </div>
                        </div>
                      </div>

                      {gallery.length > 0 && (
                        <div className="grid grid-cols-3 gap-2 pt-2 border-t border-gray-50">
                          {gallery.map((img, idx) => (
                            <button
                              key={idx}
                              type="button"
                              onClick={() =>
                                setSelectedImageMap((prev) => ({
                                  ...prev,
                                  [hotel.id]: img,
                                }))
                              }
                              className={`relative h-14 rounded-lg overflow-hidden border-2 transition cursor-pointer ${
                                currentImage === img
                                  ? "border-emerald-800"
                                  : "border-transparent opacity-70 hover:opacity-100"
                              }`}
                            >
                              <Image
                                src={img}
                                alt="Hotel detail"
                                fill
                                className="object-cover"
                              />
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* RIGHT SIDEBAR: FILTERS */}
          <div className="lg:col-span-4 space-y-6">
            <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm space-y-5">
              <div className="flex items-center justify-between border-b border-gray-100 pb-3">
                <h3 className="font-serif font-bold text-gray-900 text-sm">
                  Filter Hotels
                </h3>
                <SlidersHorizontal size={16} className="text-gray-400" />
              </div>

              <div className="space-y-2">
                <label className="text-xs font-bold text-gray-800 block">
                  Price Range (per night)
                </label>
                <input
                  type="range"
                  min={10000}
                  max={100000}
                  step={5000}
                  value={maxPrice}
                  onChange={(e) => setMaxPrice(Number(e.target.value))}
                  className="w-full accent-emerald-800 cursor-pointer"
                />
                <div className="flex justify-between text-[11px] font-semibold text-gray-500">
                  <span>LKR 10,000</span>
                  <span>LKR {maxPrice.toLocaleString()}+</span>
                </div>
              </div>

              <div className="space-y-2 pt-2 border-t border-gray-100">
                <label className="text-xs font-bold text-gray-800 block">
                  Star Rating
                </label>
                <div className="space-y-1.5 text-xs text-gray-600">
                  {[5, 4, 3, 2, 1].map((star) => (
                    <label
                      key={star}
                      className="flex items-center gap-2 cursor-pointer"
                    >
                      <input
                        type="checkbox"
                        checked={selectedStars.includes(star)}
                        onChange={() => toggleStar(star)}
                        className="rounded accent-emerald-800"
                      />
                      <span>
                        {star} Stars ({starCounts[star] ?? 0})
                      </span>
                    </label>
                  ))}
                </div>
              </div>

              <div className="space-y-2 pt-2 border-t border-gray-100">
                <label className="text-xs font-bold text-gray-800 block">
                  Hotel Type
                </label>
                <div className="space-y-1.5 text-xs text-gray-600">
                  {["Resort", "Hotel", "Villa", "Guest House", "Boutique"].map(
                    (type) => (
                      <label
                        key={type}
                        className="flex items-center gap-2 cursor-pointer"
                      >
                        <input
                          type="checkbox"
                          checked={selectedTypes.includes(type)}
                          onChange={() => toggleType(type)}
                          className="rounded accent-emerald-800"
                        />
                        <span>
                          {type} ({typeCounts[type] ?? 0})
                        </span>
                      </label>
                    )
                  )}
                </div>
              </div>

              <div className="space-y-2 pt-2 border-t border-gray-100">
                <label className="text-xs font-bold text-gray-800 block">
                  Facilities
                </label>
                <div className="space-y-1.5 text-xs text-gray-600">
                  {[
                    "Beachfront",
                    "Pool",
                    "Free WiFi",
                    "Spa",
                    "Restaurant",
                    "Family Rooms",
                  ].map((facility) => (
                    <label
                      key={facility}
                      className="flex items-center gap-2 cursor-pointer"
                    >
                      <input
                        type="checkbox"
                        checked={selectedFacilities.includes(facility)}
                        onChange={() => toggleFacility(facility)}
                        className="rounded accent-emerald-800"
                      />
                      <span>{facility}</span>
                    </label>
                  ))}
                </div>
              </div>

              <button
                type="button"
                onClick={clearAllFilters}
                className="w-full py-2.5 bg-gray-100 hover:bg-gray-200 text-gray-800 font-bold text-xs rounded-xl transition cursor-pointer"
              >
                Reset All Filters
              </button>
            </div>

            <div className="relative rounded-2xl overflow-hidden p-6 text-white bg-slate-900 space-y-3">
              <Image
                src="/images/sigiriya.jpg"
                alt="Exclusive Hotel Deals"
                fill
                className="object-cover opacity-30"
              />
              <div className="relative z-10 space-y-1">
                <span className="text-[10px] text-amber-300 font-bold uppercase tracking-widest block">
                  Discover Sri Lanka
                </span>
                <h4 className="text-lg font-serif font-bold">
                  Exclusive Hotel Deals
                </h4>
                <p className="text-xs text-gray-200">
                  Get special discounts and offers on top-rated hotels.
                </p>
              </div>

              <Link
                href="/holiday-packages"
                className="relative z-10 px-4 py-2 bg-amber-400 hover:bg-amber-500 text-gray-900 font-bold text-xs rounded-xl transition cursor-pointer inline-block"
              >
                View Offers -&gt;
              </Link>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}