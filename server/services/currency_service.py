"""Exchange rates with LKR as the base currency.

Display only: bookings and payments are still charged in LKR.
"""
import asyncio
import logging
import time

import httpx

logger = logging.getLogger(__name__)

RATES_URL = "https://open.er-api.com/v6/latest/LKR"
SUPPORTED = ("LKR", "USD", "EUR", "GBP", "AUD", "INR", "JPY", "CNY")
CACHE_SECONDS = 6 * 60 * 60
RETRY_SECONDS = 5 * 60

_cache: dict | None = None
_next_refresh = 0.0
_lock = asyncio.Lock()


class RatesUnavailable(Exception):
    pass


async def _fetch() -> dict:
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(RATES_URL)
        response.raise_for_status()
        data = response.json()
    if data.get("result") != "success":
        raise ValueError("Rate provider returned an error")
    return {
        "base": "LKR",
        "rates": {code: float(data["rates"][code]) for code in SUPPORTED},
        "updated_at": data["time_last_update_utc"],
    }


async def get_rates() -> dict:
    global _cache, _next_refresh
    async with _lock:  # one upstream call, even with many requests
        if time.monotonic() >= _next_refresh:
            try:
                _cache = await _fetch()
                _next_refresh = time.monotonic() + CACHE_SECONDS
            except (httpx.HTTPError, ValueError, KeyError):
                logger.exception("Could not refresh exchange rates")
                _next_refresh = time.monotonic() + RETRY_SECONDS
    if _cache is None:
        raise RatesUnavailable
    return _cache  # may be slightly old if the provider is down
