import os
import uuid
from typing import Optional
from fastapi import FastAPI, Form, UploadFile, File, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from auth import router as auth_router
from routers.flights import router as flights_router
from routers.hotels import router as hotels_router
from routers.bookings import router as bookings_router
from routers.payments import router as payments_router
from routers.road_trips import router as road_trips_router
from routers.safari import safari_router
from routers.group_trips import group_trips_router
from routers.contact import router as contact_router
from routers.dashboard import router as dashboard_router
from routers.destinations import (
    router as destinations_router,
    root_router as root_destinations_router,
)
from routers.users import router as users_router
from routers.family_trips import family_trips_router
from routers.adventure_trips import adventure_trips_router
from routers.articles import articles_router
from routers.culture import culture_router
from routers.packages import packages_router
from routers.explore_3d import explore_3d_router
from routers.planner import planner_api_router, planner_v1_router
from routers.currency import router as currency_router
from routers.assistant import router as assistant_router
from routers.payhere import router as payhere_router
from routers.community import router as community_router
from routers.about import about_router 
from routers import live_hotels


app = FastAPI(
    title="Lankara Travel API",
    description="Backend API for Lankara Travel - Flight, Hotel, Package & Review Platform",
    version="1.0.0"
)

# CORS Configuration
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static upload directory exists & mount static files route
REVIEW_UPLOAD_DIR = "static/uploads/reviews"
MAX_REVIEW_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB

os.makedirs(REVIEW_UPLOAD_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include Application Routers
app.include_router(auth_router)
app.include_router(flights_router)
app.include_router(hotels_router)
app.include_router(bookings_router)
app.include_router(payments_router)
app.include_router(road_trips_router)
app.include_router(safari_router)
app.include_router(group_trips_router)
app.include_router(contact_router)
app.include_router(dashboard_router)
app.include_router(destinations_router)
app.include_router(root_destinations_router)
app.include_router(users_router)
app.include_router(family_trips_router)
app.include_router(adventure_trips_router)
app.include_router(articles_router)
app.include_router(culture_router)
app.include_router(packages_router)
app.include_router(explore_3d_router)
app.include_router(planner_v1_router)
app.include_router(planner_api_router)
app.include_router(about_router)
app.include_router(community_router)
app.include_router(payhere_router)
app.include_router(assistant_router)
app.include_router(currency_router)
app.include_router(live_hotels.router)
@app.get("/")
async def root():
    return {"message": "Welcome to Lankara Travel API"}


def detect_image_extension(data: bytes) -> Optional[str]:
    """Identify the real image type from its first bytes.
    The client-supplied filename and content-type cannot be trusted."""
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    return None


# Review Submission Endpoint
@app.post("/api/v1/reviews", status_code=status.HTTP_201_CREATED)
async def create_review(
    name: str = Form(..., min_length=1, max_length=100),
    location: str = Form(..., min_length=1, max_length=150),
    rating: int = Form(..., ge=1, le=5),
    quote: str = Form(..., min_length=1, max_length=2000),
    destination_id: Optional[str] = Form(None, max_length=100),
    image: Optional[UploadFile] = File(None),
):
    image_url = None

    # Handle optional image upload
    if image and image.filename:
        contents = await image.read(MAX_REVIEW_IMAGE_BYTES + 1)

        if len(contents) > MAX_REVIEW_IMAGE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="Image must be 5 MB or smaller",
            )

        extension = detect_image_extension(contents)
        if extension is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only JPEG, PNG or WebP images are allowed",
            )

        # Never use the client-supplied filename
        safe_filename = f"{uuid.uuid4().hex}{extension}"
        file_path = os.path.join(REVIEW_UPLOAD_DIR, safe_filename)

        try:
            with open(file_path, "wb") as buffer:
                buffer.write(contents)
        except OSError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not save the uploaded image",
            )

        image_url = f"/static/uploads/reviews/{safe_filename}"

    return {
        "status": "success",
        "message": "Review submitted successfully",
        "data": {
            "name": name,
            "location": location,
            "rating": rating,
            "quote": quote,
            "destination_id": destination_id,
            "image_url": image_url,
        },
    }
