from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime


# ── Auth ──────────────────────────────────────────────────────────────────────
class UserRegister(BaseModel):
    name: str
    email: str
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    email: str
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    avatar: str
    created_at: datetime
    class Config: from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ── Places ────────────────────────────────────────────────────────────────────
class PlaceOut(BaseModel):
    id: int
    name: str
    category: str
    description: str
    city: str
    address: str
    rating: float
    image_emoji: str
    tags: str
    class Config: from_attributes = True


# ── Reviews ───────────────────────────────────────────────────────────────────
class ReviewCreate(BaseModel):
    place_id: int
    review_text: str = Field(..., min_length=10)
    rating: int = Field(..., ge=1, le=5)

class ReviewOut(BaseModel):
    id: int
    user_id: int
    place_id: int
    review_text: str
    rating: int
    result: Optional[str] = None
    confidence: Optional[float] = None
    reasons: Optional[str] = None
    analyzed: bool
    created_at: datetime
    user_name: Optional[str] = None
    user_avatar: Optional[str] = None
    class Config: from_attributes = True

class AnalyzeRequest(BaseModel):
    review_id: int

class AnalyzeResult(BaseModel):
    review_id: int
    result: str
    confidence: float
    reasons: List[str]


# ── Stats ─────────────────────────────────────────────────────────────────────
class StatsOut(BaseModel):
    total_reviews: int
    analyzed_reviews: int
    real_count: int
    fake_count: int
    real_pct: float
    fake_pct: float
    avg_confidence: float
    by_category: dict
