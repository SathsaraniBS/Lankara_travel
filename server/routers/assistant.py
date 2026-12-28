"""Trip assistant. The LLM only reads the request; every fact comes from our data."""
import json
import math
import os
import re
from datetime import date, datetime, timedelta, timezone
from typing import Optional

import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Flight, Hotel
from routers.destinations import DESTINATION_DETAILS

router = APIRouter(prefix="/api/assistant", tags=["Assistant"])

PLACES = ["colombo", "kandy", "ella", "sigiriya", "galle", "mirissa", "nuwara eliya", "yala", "dambulla"]


class TripQuery(BaseModel):
    destinations: list[str] = Field(default_factory=list, max_length=6)
    days: int = Field(3, ge=1, le=14)
    travelers: int = Field(1, ge=1, le=12)
    budget_lkr: Optional[int] = Field(None, gt=0)
    start_date: Optional[date] = None


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=500)
    previous: Optional[TripQuery] = None


def parse_rules(text: str) -> dict:
    t = text.lower()
    found: dict = {}
    places = sorted((p for p in PLACES if p in t), key=t.index)
    if places:
        found["destinations"] = places
    for key, pattern in (
        ("days", r"(\d+)\s*(?:days?|nights?|දවස්|දින)"),
        ("travelers", r"(\d+)\s*(?:people|persons?|adults?|travell?ers?|දෙනෙක්)"),
        ("budget_lkr", r"(?:budget|lkr|rs\.?)\D{0,8}?([\d,]{4,})"),
    ):
        m = re.search(pattern, t)
        if m:
            found[key] = int(m[1].replace(",", ""))
    m = re.search(r"\d{4}-\d{2}-\d{2}", t)
    if m:
        found["start_date"] = m[0]
    return found


async def parse_llm(text: str) -> Optional[dict]:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    system = (
        "Extract trip details as JSON only, with optional keys destinations (lowercase, from "
        f"{PLACES}), days, travelers, budget_lkr, start_date (YYYY-MM-DD). "
        f"Today is {date.today()}. Omit anything the user did not say."
    )
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
                json={"model": os.getenv("LLM_MODEL", "claude-haiku-5-5"), "max_tokens": 300,
                      "system": system, "messages": [{"role": "user", "content": text}]},
            )
            r.raise_for_status()
            reply = "".join(b.get("text", "") for b in r.json()["content"])
        return json.loads(reply[reply.index("{"): reply.rindex("}") + 1])
    except (httpx.HTTPError, ValueError, KeyError):
        return None  # fall back to the rules


def build_query(previous: Optional[TripQuery], found: dict) -> TripQuery:
    base = previous.model_dump() if previous else {}
    try:
        return TripQuery(**{**base, **{k: v for k, v in found.items() if v}})
    except ValidationError:
        return previous or TripQuery()


@router.post("/chat")
async def chat(req: ChatRequest, db: AsyncSession = Depends(get_db)):
    found = await parse_llm(req.message)
    q = build_query(req.previous, found if found is not None else parse_rules(req.message))
    q.destinations = [d for d in q.destinations if d in PLACES]
    result = {"query": q, "days": [], "hotels": [], "flights": [], "packing": [], "estimate_lkr": None,
              "checked_at": datetime.now(timezone.utc).isoformat(), "source": "Lankara Travels database"}
    if not q.destinations:
        return {**result, "reply": "Which places would you like to visit? For example: 4 days in Kandy and Ella for 2 people."}

    rooms = math.ceil(q.travelers / 2)
    nights = max(q.days - 1, 1)
    picked = {}
    for place in q.destinations:
        rows = (await db.execute(
            select(Hotel).where(Hotel.is_active.is_(True), Hotel.location.ilike(f"%{place}%"),
                                Hotel.rooms_available >= rooms)
            .order_by(Hotel.price_lkr).limit(3))).scalars().all()
        for h in rows:
            result["hotels"].append({"id": str(h.id), "name": h.title, "location": h.location,
                                     "price_lkr": h.price_lkr, "rating": h.rating})
        picked[place] = rows[0] if rows else None

    flights = (await db.execute(
        select(Flight).where(Flight.departure_time > datetime.utcnow(), Flight.seats_available >= q.travelers)
        .order_by(Flight.price))).scalars().all()
    result["flights"] = [
        {"id": str(f.id), "name": f"{f.airline} {f.flight_number}", "price_lkr": round(f.price),
         "route": f"{f.departure_city} → {f.destination_city}", "departs": f.departure_time.isoformat()}
        for f in flights if "colombo" in f"{f.departure_city} {f.destination_city}".lower()][:3]

    stay_cost = 0
    missing = set()
    for i in range(q.days):
        place = q.destinations[i * len(q.destinations) // q.days]
        info = DESTINATION_DETAILS.get(place, {})
        activities = info.get("popularActivities", [])
        hotel = picked.get(place)
        if i < nights:
            if hotel:
                stay_cost += hotel.price_lkr * rooms
            else:
                missing.add(place.title())
        result["days"].append({
            "day": i + 1, "city": place.title(),
            "date": str(q.start_date + timedelta(days=i)) if q.start_date else None,
            "activities": activities[i % 2::2][:2] or ["Activities: cannot be verified"],
            "hotel": hotel.title if hotel else None,
        })
    if not missing:
        result["estimate_lkr"] = stay_cost

    result["packing"] = ["Passport and travel insurance", "Light cotton clothes", "Sunscreen and insect repellent",
                         "Comfortable walking shoes"]
    if {"ella", "nuwara eliya", "kandy"} & set(q.destinations):
        result["packing"].append("Light jacket for the hill country")

    reply = f"Here is a {q.days}-day plan for {q.travelers} traveller(s)."
    if missing:
        reply += f" No hotel price could be verified for {', '.join(sorted(missing))}."
    elif q.budget_lkr:
        over = stay_cost - q.budget_lkr
        reply += " Hotel cost is over your budget." if over > 0 else " Hotel cost is within your budget."
    return {**result, "reply": reply}
