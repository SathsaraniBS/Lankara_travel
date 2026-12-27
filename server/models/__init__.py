# Import every model here so that string relationships resolve and
# Base.metadata knows every table (needed by Alembic).
from models.user import User
from models.flight import Flight
from models.flight_destination import FlightDestination
from models.hotel import Hotel
from models.booking import Booking, BookingStatus
from models.payment import Payment, PaymentStatus
from models.community import Review, Story, StoryLike
from models.contact import Contact
from models.group_trip import GroupTrip, GroupTripTestimonial
from models.road_trip import RoadTrip
from models.safari import SafariDestination, WildlifeCategory, SafariExperience
from models.about import TeamMember, AboutFeature
from models.adventure_trip import AdventureTrip
from models.article import Article, ArticleDay, NewsletterSubscriber
from models.culture import CulturalDestination, CulturalExperience
from models.explore_3d import Explore3DDestination, Explore3DRouteStop
from models.family_trip import FamilyTripDestination, FamilyTripTestimonial
from models.holiday_package import HolidayPackage
from models.planner import PlannerDistrict, TripPlan, TripPlanDay
