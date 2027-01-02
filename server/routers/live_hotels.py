"""Real Sri Lankan hotels from LiteAPI, shaped like HotelItem in HotelsClient.tsx."""
import os
import re
from datetime import date, timedelta

import httpx
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/live-hotels", tags=["live-hotels"])
BASE = "https://api.liteapi.travel/v3.0"


def _stay(check_in: str, check_out: str) -> tuple[date, date]:
    try:
        start, end = date.fromisoformat(check_in), date.fromisoformat(check_out)
        if date.today() <= start < end:
            return start, end
    except ValueError:
        pass
    start = date.today() + timedelta(days=30)
    return start, start + timedelta(days=4)


@router.get("")
def live_hotels(destination: str = "", checkIn: str = "", checkOut: str = "",
                guests: str = "2 Adults"):
    key = os.getenv("LITEAPI_KEY")
    if not key:
        raise HTTPException(500, "LITEAPI_KEY is not set")

    start, end = _stay(checkIn, checkOut)
    nights = (end - start).days
    match = re.match(r"\s*(\d+)\s*Adult", guests)
    adults = max(1, int(match.group(1))) if match else 2

    try:
        with httpx.Client(base_url=BASE, headers={"X-API-Key": key}, timeout=30) as api:
            def search(extra: dict) -> list:
                res = api.get("/data/hotels",
                              params={"countryCode": "LK", "limit": 50, **extra})
                res.raise_for_status()
                return res.json().get("data") or []

            city = destination.strip()
            hotels = search({"cityName": city}) if city else []
            if not hotels:  # no destination, or it was a hotel name
                hotels = search({})
            if not hotels:
                return []

            res = api.post("/hotels/rates", json={
                "hotelIds": [h["id"] for h in hotels],
                "checkin": start.isoformat(),
                "checkout": end.isoformat(),
                "occupancies": [{"adults": adults}],
                "currency": "LKR",
                "guestNationality": "LK",
                "maxRatesPerHotel": 1,
            })
            res.raise_for_status()
            rates = res.json().get("data") or []
    except httpx.HTTPError as exc:
        raise HTTPException(502, f"Hotel provider error: {exc}")

    prices = {}
    for item in rates:
        totals = [r["offerRetailRate"]["amount"]
                  for r in item.get("roomTypes", []) if r.get("offerRetailRate")]
        if totals:
            prices[item["hotelId"]] = round(min(totals) / nights)

    result = []
    for h in hotels:
        if h["id"] not in prices:  # not available for these dates
            continue
        result.append({
            "id": h["id"],
            "badge": "Available",
            "categoryTag": "Hotel",
            "title": h.get("name") or "Hotel",
            "rating": h.get("rating") or 0,
            "reviews_count": h.get("reviewCount") or 0,
            "location": h.get("city") or "Sri Lanka",
            "distance_from_colombo": h.get("address") or "",
            "amenities": [],
            "description": re.sub(r"<[^>]+>", " ", h.get("hotelDescription") or "").strip()[:300],
            "price_lkr": prices[h["id"]],
            "main_image": h.get("main_photo") or "",
            "gallery": [],
            "stars": int(h.get("stars") or 0),
            "type": "Hotel",
        })
    return result