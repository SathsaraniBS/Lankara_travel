import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import Link from "next/link";
import Image from "next/image";
import {
  User,
  Compass,
  Heart,
  Star,
  Bookmark,
  Settings,
  Mail,
  MapPin,
  Calendar,
  Send,
  ChevronRight,
} from "lucide-react";
import Footer from "@/components/layout/Footer";
import ProfileEditorClient from "./ProfileEditorClient";

export interface TripItem {
  id: string;
  title: string;
  location: string;
  date: string;
  status: string;
  image?: string;
}

export interface FavoriteItem {
  id: string;
  name: string;
  slug?: string;
  image?: string;
}

export interface UserProfileData {
  id: string;
  full_name: string;
  email: string;
  phone_number?: string;
  location?: string;
  bio?: string;
  role: string;
  avatar_url?: string;
  stats: {
    trips_planned: number;
    destinations_visited: number;
    reviews_written: number;
    favorite_places: number;
  };
  recent_trips: TripItem[];
  favorites: FavoriteItem[];
}

const API_ORIGIN = (process.env.API_URL || process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "").replace(/\/api$/, "");

async function fetchCurrentUser(token: string): Promise<UserProfileData | null> {
  try {
    const res = await fetch(`${API_ORIGIN}/api/auth/me`, {
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
      },
      cache: "no-store",
    });

    if (res.status === 401 || res.status === 403) {
      return null;
    }

    if (!res.ok) {
      throw new Error(`Failed to load profile (${res.status})`);
    }

    const user = await res.json();

    // Optionally fetch real bookings if available
    let trips: TripItem[] = [];
    try {
      const bookingsRes = await fetch(`${API_ORIGIN}/api/bookings`, {
        headers: { Authorization: `Bearer ${token}` },
        cache: "no-store",
      });
      if (bookingsRes.ok) {
        const bookingsData = await bookingsRes.json();
        const list = Array.isArray(bookingsData)
          ? bookingsData
          : Array.isArray(bookingsData?.items)
          ? bookingsData.items
          : [];

        trips = list.slice(0, 4).map((b: any, idx: number) => ({
          id: String(b.id ?? idx),
          title: b.title || b.hotel_name || b.package_name || "Trip Booking",
          location: b.location || b.destination || "Sri Lanka",
          date:
            b.check_in && b.check_out
              ? `${b.check_in} - ${b.check_out}`
              : b.created_at
              ? new Date(b.created_at).toLocaleDateString()
              : "Scheduled",
          status: b.status || "Planned",
          image: b.image || "/images/sigiriya.jpg",
        }));
      }
    } catch {
      trips = [];
    }

    const favorites: FavoriteItem[] = Array.isArray(user.favorites)
      ? user.favorites.map((f: any, idx: number) => ({
          id: String(f.id ?? idx),
          name: f.name || f.title || "Destination",
          slug: f.slug,
          image: f.image || "/images/colombo.jpg",
        }))
      : [];

    return {
      id: String(user.id ?? ""),
      full_name: user.full_name || user.name || "Traveler",
      email: user.email || "",
      phone_number: user.phone_number || "",
      location: user.location || "",
      bio: user.bio || "",
      role: user.role || (user.is_admin ? "Admin" : "Traveler"),
      avatar_url: user.avatar_url || "/images/colombo.jpg",
      stats: {
        trips_planned: Number(user.stats?.trips_planned ?? trips.length ?? 0),
        destinations_visited: Number(user.stats?.destinations_visited ?? 0),
        reviews_written: Number(user.stats?.reviews_written ?? 0),
        favorite_places: Number(user.stats?.favorite_places ?? favorites.length ?? 0),
      },
      recent_trips: trips,
      favorites,
    };
  } catch (err) {
    console.error("Profile fetch error:", err);
    return null;
  }
}

export default async function ProfilePage() {
  const cookieStore = await cookies();
  const token =
    cookieStore.get("access_token")?.value ||
    cookieStore.get("token")?.value ||
    "";

  if (!token) {
    redirect("/login?next=/profile");
  }

  const profile = await fetchCurrentUser(token);

  if (!profile) {
    redirect("/login?next=/profile");
  }

  return (
    <div className="min-h-screen bg-[#faf9f6] text-gray-800 font-sans flex flex-col justify-between">
      <div>
        {/* Banner Hero Section */}
        <section className="relative w-full h-[280px] sm:h-[320px] bg-slate-900 overflow-hidden">
          <Image
            src="/images/sigiriya.jpg"
            alt="Profile Banner"
            fill
            className="object-cover opacity-60"
            priority
          />
          <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-black/40 to-transparent" />

          <div className="relative z-10 max-w-7xl mx-auto h-full px-6 flex flex-col justify-center">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-amber-400 text-xs font-medium uppercase tracking-widest flex items-center gap-1 mb-1">
                  👋 Welcome Back,
                </span>
                <h1 className="text-3xl sm:text-4xl md:text-5xl font-serif font-bold text-white">
                  {profile.full_name}
                </h1>
                <p className="text-gray-200 text-xs sm:text-sm mt-2 font-serif italic">
                  Keep exploring, keep creating memories!
                </p>
              </div>

              <div className="hidden md:block text-right text-amber-300 font-serif italic text-lg leading-snug">
                <p>Sri Lanka is always a</p>
                <p>good idea ♡</p>
              </div>
            </div>
          </div>
        </section>

        {/* Main Profile Layout */}
        <main className="max-w-7xl mx-auto px-6 -mt-10 relative z-20 pb-16 space-y-10">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            {/* Left Sidebar Menu */}
            <div className="lg:col-span-3 bg-white p-4 rounded-2xl border border-gray-100 shadow-sm space-y-1">
              <Link
                href="/profile"
                className="flex items-center gap-3 px-4 py-2.5 rounded-xl bg-emerald-50 text-emerald-800 font-semibold text-xs transition"
              >
                <User className="w-4 h-4 text-emerald-700" /> Profile
              </Link>
              <Link
                href="/bookings"
                className="flex items-center gap-3 px-4 py-2.5 rounded-xl text-gray-600 hover:bg-gray-50 text-xs font-medium transition"
              >
                <Compass className="w-4 h-4 text-gray-400" /> My Bookings
              </Link>
              <Link
                href="#favorites"
                className="flex items-center gap-3 px-4 py-2.5 rounded-xl text-gray-600 hover:bg-gray-50 text-xs font-medium transition"
              >
                <Heart className="w-4 h-4 text-gray-400" /> Favorites
              </Link>
              <Link
                href="/planning-a-trip"
                className="flex items-center gap-3 px-4 py-2.5 rounded-xl text-gray-600 hover:bg-gray-50 text-xs font-medium transition"
              >
                <Bookmark className="w-4 h-4 text-gray-400" /> Plan a Trip
              </Link>
              <Link
                href="#edit-profile"
                className="flex items-center gap-3 px-4 py-2.5 rounded-xl text-gray-600 hover:bg-gray-50 text-xs font-medium transition"
              >
                <Settings className="w-4 h-4 text-gray-400" /> Edit Details
              </Link>
            </div>

            {/* Right Content */}
            <div className="lg:col-span-9 space-y-8">
              {/* User Card & Stats */}
              <div className="grid grid-cols-1 md:grid-cols-12 gap-6">
                <div className="md:col-span-7 bg-white p-6 rounded-2xl border border-gray-100 shadow-sm flex flex-col sm:flex-row items-center sm:items-start gap-5">
                  <div className="relative w-20 h-20 rounded-full overflow-hidden shrink-0 border-2 border-emerald-600">
                    <Image
                      src={profile.avatar_url || "/images/colombo.jpg"}
                      alt={profile.full_name}
                      fill
                      className="object-cover"
                    />
                  </div>

                  <div className="space-y-2 text-center sm:text-left flex-1">
                    <div className="flex items-center justify-center sm:justify-start gap-2">
                      <h2 className="text-xl font-serif font-bold text-gray-900">
                        {profile.full_name}
                      </h2>
                      <span className="bg-emerald-50 text-emerald-800 text-[10px] font-semibold px-2 py-0.5 rounded-full border border-emerald-200">
                        {profile.role}
                      </span>
                    </div>

                    <p className="text-xs text-gray-500 flex items-center justify-center sm:justify-start gap-1">
                      <Mail className="w-3.5 h-3.5 text-emerald-700" />
                      {profile.email}
                    </p>

                    {profile.location && (
                      <p className="text-xs text-gray-500 flex items-center justify-center sm:justify-start gap-1">
                        <MapPin className="w-3.5 h-3.5 text-emerald-700" />
                        {profile.location}
                      </p>
                    )}

                    {profile.bio && (
                      <p className="text-xs text-gray-600 italic pt-1 border-t border-gray-100 leading-relaxed">
                        &quot;{profile.bio}&quot;
                      </p>
                    )}
                  </div>
                </div>

                {/* Real Travel Stats */}
                <div className="md:col-span-5 bg-white p-6 rounded-2xl border border-gray-100 shadow-sm space-y-4">
                  <h3 className="font-serif font-bold text-gray-900 text-sm flex items-center gap-2">
                    📊 Travel Stats
                  </h3>

                  <div className="grid grid-cols-2 gap-4 pt-1">
                    <div className="flex items-center gap-3 p-2 rounded-xl bg-gray-50/80">
                      <Compass className="w-5 h-5 text-emerald-800 shrink-0" />
                      <div>
                        <div className="text-lg font-bold text-gray-900 leading-tight">
                          {profile.stats.trips_planned}
                        </div>
                        <div className="text-[10px] text-gray-500">Trips / Bookings</div>
                      </div>
                    </div>

                    <div className="flex items-center gap-3 p-2 rounded-xl bg-gray-50/80">
                      <MapPin className="w-5 h-5 text-amber-500 shrink-0" />
                      <div>
                        <div className="text-lg font-bold text-gray-900 leading-tight">
                          {profile.stats.destinations_visited}
                        </div>
                        <div className="text-[10px] text-gray-500">Destinations Visited</div>
                      </div>
                    </div>

                    <div className="flex items-center gap-3 p-2 rounded-xl bg-gray-50/80">
                      <Star className="w-5 h-5 text-amber-400 shrink-0" />
                      <div>
                        <div className="text-lg font-bold text-gray-900 leading-tight">
                          {profile.stats.reviews_written}
                        </div>
                        <div className="text-[10px] text-gray-500">Reviews Written</div>
                      </div>
                    </div>

                    <div className="flex items-center gap-3 p-2 rounded-xl bg-gray-50/80">
                      <Heart className="w-5 h-5 text-rose-500 shrink-0" />
                      <div>
                        <div className="text-lg font-bold text-gray-900 leading-tight">
                          {profile.stats.favorite_places}
                        </div>
                        <div className="text-[10px] text-gray-500">Favorite Places</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Interactive Edit Form */}
              <div id="edit-profile">
                <ProfileEditorClient initialProfile={profile} />
              </div>

              {/* Recent Trips / Bookings */}
              <div id="trips" className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-serif font-bold text-gray-900 text-lg flex items-center gap-2">
                      <Compass className="w-5 h-5 text-emerald-800" /> Recent Bookings & Trips
                    </h3>
                    <p className="text-xs text-gray-500">Live records linked to your account.</p>
                  </div>
                  <Link
                    href="/bookings"
                    className="text-xs text-emerald-800 font-semibold hover:underline flex items-center gap-1"
                  >
                    View All Bookings →
                  </Link>
                </div>

                {profile.recent_trips.length === 0 ? (
                  <div className="bg-white rounded-2xl border border-gray-100 p-8 text-center space-y-2">
                    <p className="text-sm font-semibold text-gray-700">No trips or bookings yet</p>
                    <p className="text-xs text-gray-400">
                      Start planning a trip or explore destinations to create your first booking.
                    </p>
                    <div className="pt-2">
                      <Link
                        href="/planning-a-trip"
                        className="inline-block px-4 py-2 bg-emerald-800 hover:bg-emerald-900 text-white text-xs font-semibold rounded-xl transition"
                      >
                        Plan Your Trip →
                      </Link>
                    </div>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
                    {profile.recent_trips.map((trip) => (
                      <div
                        key={trip.id}
                        className="bg-white rounded-2xl border border-gray-100 overflow-hidden shadow-sm hover:shadow-md transition group"
                      >
                        <div className="relative h-32 w-full overflow-hidden">
                          <Image
                            src={trip.image || "/images/sigiriya.jpg"}
                            alt={trip.title}
                            fill
                            className="object-cover group-hover:scale-105 transition duration-300"
                          />
                        </div>
                        <div className="p-3 space-y-1.5">
                          <div className="flex items-center gap-1 text-[10px] text-gray-500">
                            <MapPin className="w-3 h-3 text-emerald-700" />
                            <span>{trip.location}</span>
                          </div>
                          <h4 className="font-semibold text-gray-900 text-xs leading-snug">
                            {trip.title}
                          </h4>
                          <p className="text-[10px] text-gray-400 flex items-center gap-1">
                            <Calendar className="w-3 h-3" /> {trip.date}
                          </p>
                          <div className="pt-2">
                            <span className="bg-emerald-50 text-emerald-800 text-[9px] font-semibold px-2 py-0.5 rounded">
                              {trip.status}
                            </span>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Favorites & Quick Links */}
              <div className="grid grid-cols-1 md:grid-cols-12 gap-6">
                <div
                  id="favorites"
                  className="md:col-span-6 bg-white p-6 rounded-2xl border border-gray-100 shadow-sm space-y-4"
                >
                  <div className="flex items-center justify-between pb-2 border-b border-gray-100">
                    <div>
                      <h3 className="font-serif font-bold text-gray-900 text-sm flex items-center gap-2">
                        <Heart className="w-4 h-4 text-rose-500" /> Favorite Destinations
                      </h3>
                      <p className="text-[10px] text-gray-400">Saved destinations from your profile</p>
                    </div>
                    <Link
                      href="/destinations"
                      className="text-[10px] text-emerald-800 font-semibold hover:underline"
                    >
                      Explore All →
                    </Link>
                  </div>

                  {profile.favorites.length === 0 ? (
                    <p className="text-xs text-gray-400 py-4">
                      No saved favorites yet. Browse{" "}
                      <Link href="/destinations" className="text-emerald-800 underline">
                        destinations
                      </Link>{" "}
                      to save places.
                    </p>
                  ) : (
                    <div className="grid grid-cols-4 gap-3">
                      {profile.favorites.map((fav) => (
                        <Link
                          key={fav.id}
                          href={fav.slug ? `/destinations/${fav.slug}` : "/destinations"}
                          className="text-center space-y-1 group"
                        >
                          <div className="relative h-16 w-full rounded-xl overflow-hidden border border-gray-100">
                            <Image
                              src={fav.image || "/images/colombo.jpg"}
                              alt={fav.name}
                              fill
                              className="object-cover group-hover:scale-105 transition"
                            />
                          </div>
                          <p className="text-[10px] font-semibold text-gray-800 truncate">
                            {fav.name}
                          </p>
                        </Link>
                      ))}
                    </div>
                  )}
                </div>

                <div className="md:col-span-6 bg-white p-6 rounded-2xl border border-gray-100 shadow-sm space-y-4">
                  <div className="pb-2 border-b border-gray-100">
                    <h3 className="font-serif font-bold text-gray-900 text-sm flex items-center gap-2">
                      <Send className="w-4 h-4 text-emerald-800" /> Quick Links
                    </h3>
                    <p className="text-[10px] text-gray-400">Direct navigation to key workflows</p>
                  </div>

                  <div className="grid grid-cols-2 gap-3 text-xs">
                    <Link
                      href="/bookings"
                      className="p-3 bg-gray-50 rounded-xl hover:bg-emerald-50 transition flex items-center justify-between group border border-gray-100"
                    >
                      <div>
                        <p className="font-semibold text-gray-900 text-xs">My Bookings</p>
                        <p className="text-[10px] text-gray-400">Manage reservations</p>
                      </div>
                      <ChevronRight className="w-4 h-4 text-gray-400 group-hover:translate-x-0.5 transition" />
                    </Link>

                    <Link
                      href="/destinations"
                      className="p-3 bg-gray-50 rounded-xl hover:bg-emerald-50 transition flex items-center justify-between group border border-gray-100"
                    >
                      <div>
                        <p className="font-semibold text-gray-900 text-xs">Destinations</p>
                        <p className="text-[10px] text-gray-400">Browse Sri Lanka</p>
                      </div>
                      <ChevronRight className="w-4 h-4 text-gray-400 group-hover:translate-x-0.5 transition" />
                    </Link>

                    <Link
                      href="/planning-a-trip"
                      className="p-3 bg-gray-50 rounded-xl hover:bg-emerald-50 transition flex items-center justify-between group border border-gray-100"
                    >
                      <div>
                        <p className="font-semibold text-gray-900 text-xs">Trip Planner</p>
                        <p className="text-[10px] text-gray-400">Build itinerary</p>
                      </div>
                      <ChevronRight className="w-4 h-4 text-gray-400 group-hover:translate-x-0.5 transition" />
                    </Link>

                    <Link
                      href="/explore-3d"
                      className="p-3 bg-gray-50 rounded-xl hover:bg-emerald-50 transition flex items-center justify-between group border border-gray-100"
                    >
                      <div>
                        <p className="font-semibold text-gray-900 text-xs">3D Explorer</p>
                        <p className="text-[10px] text-gray-400">Interactive maps</p>
                      </div>
                      <ChevronRight className="w-4 h-4 text-gray-400 group-hover:translate-x-0.5 transition" />
                    </Link>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </main>
      </div>

      <Footer />
    </div>
  );
}