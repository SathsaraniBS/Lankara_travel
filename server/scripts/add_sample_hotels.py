"""Add SAMPLE hotels for places that have none. Safe to run more than once.

These are demo records with made-up names and prices, not real businesses.
Run from the server folder:  python -m scripts.add_sample_hotels
"""
import asyncio

from sqlalchemy import select

from database import AsyncSessionLocal, engine
from models import Hotel

# place: sample price per night in LKR
PLACES = {"Colombo": 15000, "Kandy": 12000, "Ella": 9000, "Sigiriya": 11000, "Galle": 13000,
          "Mirissa": 10000, "Nuwara Eliya": 12000, "Yala": 14000, "Dambulla": 9500}


async def main() -> None:
    async with AsyncSessionLocal() as db:
        for place, price in PLACES.items():
            found = await db.scalar(select(Hotel.id).where(Hotel.location.ilike(f"%{place}%")).limit(1))
            if found:
                print(f"{place}: already has a hotel")
                continue
            db.add(Hotel(title=f"Sample Stay {place}", location=place, price_lkr=price,
                         description="Demo data. Not a real hotel.", badge="Sample", reviews_count=0))
            print(f"{place}: added Sample Stay {place} (LKR {price})")
        await db.commit()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
