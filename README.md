cd C:\travel-test\server
uvicorn main:app --reload

admin email = admin@lankaratravel.com
this is tech stack use this project.Frontend:      Next.js + TypeScript + Tailwind
Backend:       FastAPI (Python)
Database:      PostgreSQL + SQLAlchemy + Redis
Task Queue:    Celery (AI background jobs)
AI/ML:         scikit-learn + LangChain + Hugging Face
Auth:          JWT (python-jose)
Payments:      Stripe Python SDK
Hosting:       Vercel (FE) + Railway/Render (FastAPI + Celery workers)bash

# Lankara Travels

A full-stack travel booking web application for Sri Lanka, with hotel and flight bookings, sandbox payments, traveller reviews and a natural-language trip planner.

## Features

- **Trip planner:** describe a trip in plain language and get a day-by-day plan. Hotels, flights and prices come from the database, never from a language model. An LLM (optional) is used only to read the request; without an API key a rule-based parser is used.
- **Live hotel data:** a backend router fetches Sri Lankan hotels from LiteAPI.
- **Bookings:** hotel and flight bookings with a "My Bookings" page and a user dashboard.
- **Payments:** PayHere **sandbox** checkout. The payment hash is generated on the server, and a booking is confirmed only after the signature, currency and amount of PayHere's notification are verified.
- **Currency converter:** prices on supported pages can be shown in other currencies. Payments are charged in LKR.
- **Community:** traveller reviews with ratings calculated from stored data.
- **Accounts:** JWT authentication and admin-only write endpoints.

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Backend | FastAPI, async SQLAlchemy, Alembic |
| Database | PostgreSQL |
| Integrations | PayHere (sandbox), LiteAPI, ExchangeRate-API, Anthropic API (optional) |

## Getting started

Requirements: Python 3.12, Node.js, PostgreSQL. Commands are for Windows.

### Backend

```cmd
cd server
python -m venv .venv
.venv\Scripts\activate
pip install fastapi uvicorn "sqlalchemy[asyncio]" asyncpg alembic python-dotenv pydantic-settings "pydantic[email]" "python-jose[cryptography]" passlib "bcrypt==4.0.1" python-multipart redis stripe httpx
```

Create `server/.env`:

```ini
DATABASE_URL=postgresql+asyncpg://USER:PASSWORD@localhost:5432/lankara_travel
SECRET_KEY=a-long-random-string

# Optional
LITEAPI_KEY=
PAYHERE_MERCHANT_ID=
PAYHERE_MERCHANT_SECRET=
PAYHERE_NOTIFY_BASE=
ANTHROPIC_API_KEY=
```

Create the database, then run:

```cmd
alembic upgrade head
uvicorn main:app --reload
```

API documentation: http://localhost:8000/docs

To add sample data, set `SEED_ADMIN_PASSWORD` and `SEED_USER_PASSWORD`, then run `python seed_data.py`.

### Frontend

```cmd
cd client-next
npm install
npm run dev
```

Open http://localhost:3000

### Testing payments locally

PayHere cannot reach `localhost`. Run `ngrok http 8000`, set `PAYHERE_NOTIFY_BASE` to the public HTTPS URL and restart the backend. Use only PayHere's sandbox test cards.

## Known limitations

- Payments run in sandbox mode only.
- The trip planner and bookings use data stored in the database, which includes sample records.
- Visa rules and opening hours are not verified by the trip planner.
- There is no automated test suite yet.

## Author

[SathsaraniBS](https://github.com/SathsaraniBS)