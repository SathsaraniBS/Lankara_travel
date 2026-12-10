"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { Edit2, Check, AlertCircle } from "lucide-react";
import type { UserProfileData } from "./page";

export default function ProfileEditorClient({
  initialProfile,
}: {
  initialProfile: UserProfileData;
}) {
  const router = useRouter();
  const [fullName, setFullName] = useState(initialProfile.full_name);
  const [phoneNumber, setPhoneNumber] = useState(initialProfile.phone_number || "");
  const [location, setLocation] = useState(initialProfile.location || "");
  const [bio, setBio] = useState(initialProfile.bio || "");
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<{ type: "success" | "error"; text: string } | null>(
    null
  );

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setMessage(null);

    try {
      const res = await fetch("/api/auth/me", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: fullName,
          phone_number: phoneNumber,
          location,
          bio,
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Update failed (${res.status})`);
      }

      setMessage({ type: "success", text: "Profile updated successfully." });
      router.refresh();
    } catch (err: any) {
      setMessage({
        type: "error",
        text: err?.message || "Could not update profile.",
      });
    } finally {
      setSaving(false);
    }
  }

  return (
    <form
      onSubmit={handleSave}
      className="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm space-y-4"
    >
      <div className="flex items-center justify-between pb-3 border-b border-gray-100">
        <div>
          <h3 className="font-serif font-bold text-gray-900 text-sm flex items-center gap-2">
            <Edit2 className="w-4 h-4 text-emerald-800" />
            Edit Profile
          </h3>
          <p className="text-[11px] text-gray-400">
            Update your personal information in PostgreSQL via FastAPI.
          </p>
        </div>

        <button
          type="submit"
          disabled={saving}
          className="px-4 py-1.5 bg-emerald-800 hover:bg-emerald-900 disabled:opacity-60 text-white font-semibold text-xs rounded-lg transition cursor-pointer"
        >
          {saving ? "Saving..." : "Save Changes"}
        </button>
      </div>

      {message && (
        <div
          className={`p-3 rounded-xl text-xs flex items-center gap-2 ${
            message.type === "success"
              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
              : "bg-rose-50 text-rose-800 border border-rose-200"
          }`}
        >
          {message.type === "success" ? <Check size={14} /> : <AlertCircle size={14} />}
          <span>{message.text}</span>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
        <div className="space-y-1">
          <label className="text-gray-500 font-medium">Full Name</label>
          <input
            type="text"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="w-full bg-gray-50 border border-gray-200 rounded-lg p-2.5 text-gray-800 focus:outline-none focus:border-emerald-600"
            required
          />
        </div>

        <div className="space-y-1">
          <label className="text-gray-500 font-medium">Email Address</label>
          <input
            type="email"
            value={initialProfile.email}
            disabled
            className="w-full bg-gray-100 border border-gray-200 rounded-lg p-2.5 text-gray-500 cursor-not-allowed"
          />
        </div>

        <div className="space-y-1">
          <label className="text-gray-500 font-medium">Phone Number</label>
          <input
            type="text"
            value={phoneNumber}
            onChange={(e) => setPhoneNumber(e.target.value)}
            className="w-full bg-gray-50 border border-gray-200 rounded-lg p-2.5 text-gray-800 focus:outline-none focus:border-emerald-600"
          />
        </div>

        <div className="space-y-1">
          <label className="text-gray-500 font-medium">Location</label>
          <input
            type="text"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            className="w-full bg-gray-50 border border-gray-200 rounded-lg p-2.5 text-gray-800 focus:outline-none focus:border-emerald-600"
          />
        </div>

        <div className="sm:col-span-2 space-y-1">
          <label className="text-gray-500 font-medium">Bio</label>
          <textarea
            rows={2}
            value={bio}
            onChange={(e) => setBio(e.target.value)}
            className="w-full bg-gray-50 border border-gray-200 rounded-lg p-2.5 text-gray-800 focus:outline-none focus:border-emerald-600 resize-none"
          />
        </div>
      </div>
    </form>
  );
}