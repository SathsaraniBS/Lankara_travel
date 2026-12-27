"""One-time conversion of USD flight/hotel prices to LKR.

Run from the server folder (dry run first):
    python -m scripts.convert_prices_to_lkr
    python -m scripts.convert_prices_to_lkr --apply
"""
import asyncio
import sys

from sqlalchemy import select

from database import AsyncSessionLocal, engine
from models import Flight, Hotel
from services.currency_service import get_rates

# Prices below this are treated as USD, so running twice changes nothing
USD_LIMIT = 5000


async def main(apply: bool) -> None:
    lkr_per_usd = 1 / (await get_rates())["rates"]["USD"]
    print(f"1 USD = {lkr_per_usd:.2f} LKR")
    async with AsyncSessionLocal() as db:
        for model, field, label in ((Flight, "price", "flight_number"), (Hotel, "price_lkr", "title")):
            rows = await db.execute(select(model).where(getattr(model, field) < USD_LIMIT))
            for row in rows.scalars():
                old = getattr(row, field)
                new = round(old * lkr_per_usd)
                print(f"{getattr(row, label)}: {old} -> {new}")
                setattr(row, field, new)
        if apply:
            await db.commit()
            print("Saved.")
        else:
            print("Dry run. Nothing saved.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main("--apply" in sys.argv))
