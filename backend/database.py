"""Database models and session management."""
import json
from datetime import datetime, timezone
from sqlalchemy import (
    create_engine, Column, Integer, Float, String,
    Boolean, DateTime, Text, ForeignKey
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from backend.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id       = Column(Integer, primary_key=True, index=True)
    name     = Column(String(100), nullable=False)
    email    = Column(String(200), unique=True, index=True, nullable=False)
    password = Column(String(200), nullable=False)
    avatar   = Column(String(10), default="👤")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    reviews  = relationship("Review", back_populates="user")


class Place(Base):
    __tablename__ = "places"
    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(200), nullable=False)
    category    = Column(String(50), nullable=False)   # restaurant|hotel|tourist
    description = Column(Text)
    city        = Column(String(100))
    address     = Column(String(300))
    rating      = Column(Float, default=4.0)
    image_emoji = Column(String(10), default="🏛️")
    tags        = Column(Text, default="[]")           # JSON list
    reviews     = relationship("Review", back_populates="place")


class Review(Base):
    __tablename__ = "reviews"
    id           = Column(Integer, primary_key=True, index=True)
    user_id      = Column(Integer, ForeignKey("users.id"), nullable=False)
    place_id     = Column(Integer, ForeignKey("places.id"), nullable=False)
    review_text  = Column(Text, nullable=False)
    rating       = Column(Integer, default=5)
    result       = Column(String(10), nullable=True)   # Real | Fake
    confidence   = Column(Float, nullable=True)
    reasons      = Column(Text, nullable=True)          # JSON list
    analyzed     = Column(Boolean, default=False)
    created_at   = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    user         = relationship("User", back_populates="reviews")
    place        = relationship("Place", back_populates="reviews")


def init_db():
    import os
    os.makedirs("data", exist_ok=True)
    Base.metadata.create_all(bind=engine)
    _seed_data()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _seed_data():
    """Seed sample places if DB is empty."""
    db = SessionLocal()
    try:
        if db.query(Place).count() > 0:
            return
        places = [
            Place(name="The Grand Spice Kitchen", category="restaurant",
                  description="Award-winning Indian cuisine with a modern twist. Known for its aromatic biryanis and tandoor specialties.",
                  city="Mumbai", address="12 Marine Drive", rating=4.7, image_emoji="🍛",
                  tags='["Indian","Biryani","Fine Dining"]'),
            Place(name="Sakura Japanese Bistro", category="restaurant",
                  description="Authentic Japanese dining experience with fresh sushi, ramen, and teppanyaki.",
                  city="Delhi", address="45 Connaught Place", rating=4.5, image_emoji="🍣",
                  tags='["Japanese","Sushi","Ramen"]'),
            Place(name="The Rustic Burger Co.", category="restaurant",
                  description="Gourmet burgers made with locally sourced ingredients. Best fries in town.",
                  city="Bangalore", address="7 MG Road", rating=4.3, image_emoji="🍔",
                  tags='["American","Burgers","Casual"]'),
            Place(name="Café Monsoon", category="restaurant",
                  description="Cozy café with stunning views, artisan coffee, and all-day breakfast.",
                  city="Goa", address="Beach Road, Panjim", rating=4.6, image_emoji="☕",
                  tags='["Café","Breakfast","Coffee"]'),
            Place(name="The Oberoi Grand", category="hotel",
                  description="Iconic 5-star luxury hotel with world-class amenities, spa, and rooftop pool.",
                  city="Kolkata", address="15 Jawaharlal Nehru Road", rating=4.9, image_emoji="🏨",
                  tags='["Luxury","5-Star","Spa"]'),
            Place(name="Zostel Backpackers Hostel", category="hotel",
                  description="Vibrant budget hostel with a social atmosphere, rooftop hangout, and city tours.",
                  city="Jaipur", address="Near Hawa Mahal", rating=4.4, image_emoji="🛏️",
                  tags='["Budget","Hostel","Social"]'),
            Place(name="Treehouse Resort & Spa", category="hotel",
                  description="Unique eco-resort nestled in the forest with treehouse cottages and nature walks.",
                  city="Coorg", address="Forest Road, Madikeri", rating=4.8, image_emoji="🌿",
                  tags='["Eco","Resort","Nature"]'),
            Place(name="City Suites Business Hotel", category="hotel",
                  description="Modern business hotel with conference facilities, fast WiFi, and airport shuttle.",
                  city="Chennai", address="Anna Salai", rating=4.2, image_emoji="🏢",
                  tags='["Business","Modern","WiFi"]'),
            Place(name="Taj Mahal", category="tourist",
                  description="One of the Seven Wonders of the World. A stunning white marble mausoleum built by Emperor Shah Jahan.",
                  city="Agra", address="Dharmapuri, Forest Colony", rating=4.9, image_emoji="🕌",
                  tags='["Heritage","UNESCO","Monument"]'),
            Place(name="Kerala Backwaters", category="tourist",
                  description="Serene network of lagoons, lakes, and canals. Houseboat cruises through lush greenery.",
                  city="Alleppey", address="Alleppey, Kerala", rating=4.8, image_emoji="🚤",
                  tags='["Nature","Houseboat","Scenic"]'),
            Place(name="Hampi Ruins", category="tourist",
                  description="Ancient ruins of the Vijayanagara Empire. A UNESCO World Heritage Site with stunning boulder landscapes.",
                  city="Hampi", address="Hampi, Karnataka", rating=4.7, image_emoji="🏛️",
                  tags='["Heritage","Ruins","History"]'),
            Place(name="Pangong Lake", category="tourist",
                  description="Breathtaking high-altitude lake on the India-China border. Famous for its changing blue colors.",
                  city="Ladakh", address="Pangong, Leh", rating=4.9, image_emoji="🏔️",
                  tags='["Adventure","Lake","Mountains"]'),
        ]
        db.add_all(places)
        db.commit()
    finally:
        db.close()
