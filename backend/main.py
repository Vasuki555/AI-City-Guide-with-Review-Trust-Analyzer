"""FastAPI application — AI City Guide with Review Trust Analyzer."""
import json, logging
from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from backend.database import init_db, get_db, User, Place, Review
from backend.schemas import (
    UserRegister, UserLogin, Token, UserOut,
    PlaceOut, ReviewCreate, ReviewOut, AnalyzeRequest, AnalyzeResult, StatsOut,
)
from backend.auth import hash_password, verify_password, create_token, get_current_user, get_optional_user
from backend.analyzer import try_llm_analysis

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initialising database...")
    init_db()
    logger.info("Ready.")
    yield

app = FastAPI(title="AI City Guide API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


# ── Auth ──────────────────────────────────────────────────────────────────────
@app.post("/auth/register", response_model=Token)
def register(body: UserRegister, db: Session = Depends(get_db)):
    email = body.email.strip().lower()          # always lowercase
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(400, "Email already registered")
    avatars = ["👤","🧑","👩","🧔","👨‍💼","👩‍💼","🧑‍💻","👩‍🍳","🧑‍🎨"]
    import random
    user = User(name=body.name.strip(), email=email,
                password=hash_password(body.password),
                avatar=random.choice(avatars))
    db.add(user); db.commit(); db.refresh(user)
    logger.info(f"New user registered: {email}")
    return Token(access_token=create_token(user.id), user=UserOut.model_validate(user))


@app.post("/auth/login", response_model=Token)
def login(body: UserLogin, db: Session = Depends(get_db)):
    email = body.email.strip().lower()          # always lowercase
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(body.password, user.password):
        raise HTTPException(401, "Invalid email or password")
    logger.info(f"User logged in: {email}")
    return Token(access_token=create_token(user.id), user=UserOut.model_validate(user))


@app.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


# ── Places ────────────────────────────────────────────────────────────────────
@app.get("/places", response_model=List[PlaceOut])
def get_places(
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Place)
    if category and category != "all":
        q = q.filter(Place.category == category)
    if search:
        q = q.filter(Place.name.ilike(f"%{search}%"))
    return q.all()


@app.get("/places/{place_id}", response_model=PlaceOut)
def get_place(place_id: int, db: Session = Depends(get_db)):
    p = db.query(Place).filter(Place.id == place_id).first()
    if not p:
        raise HTTPException(404, "Place not found")
    return p


# ── Reviews ───────────────────────────────────────────────────────────────────
@app.get("/reviews", response_model=List[ReviewOut])
def get_reviews(
    place_id: Optional[int] = Query(None),
    result_filter: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(100),
    db: Session = Depends(get_db),
):
    q = db.query(Review)
    if place_id:
        q = q.filter(Review.place_id == place_id)
    if result_filter and result_filter != "All":
        q = q.filter(Review.result == result_filter)
    if search:
        q = q.filter(Review.review_text.ilike(f"%{search}%"))
    reviews = q.order_by(Review.created_at.desc()).limit(limit).all()
    out = []
    for r in reviews:
        d = ReviewOut.model_validate(r)
        d.user_name = r.user.name if r.user else "Unknown"
        d.user_avatar = r.user.avatar if r.user else "👤"
        out.append(d)
    return out


@app.post("/add-review", response_model=ReviewOut)
def add_review(
    body: ReviewCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    place = db.query(Place).filter(Place.id == body.place_id).first()
    if not place:
        raise HTTPException(404, "Place not found")
    review = Review(user_id=user.id, place_id=body.place_id,
                    review_text=body.review_text, rating=body.rating)
    db.add(review); db.commit(); db.refresh(review)
    # Update place avg rating
    all_ratings = [r.rating for r in db.query(Review).filter(Review.place_id == body.place_id).all()]
    place.rating = round(sum(all_ratings) / len(all_ratings), 1)
    db.commit()
    d = ReviewOut.model_validate(review)
    d.user_name = user.name; d.user_avatar = user.avatar
    return d


@app.post("/analyze-review", response_model=AnalyzeResult)
def analyze_review_endpoint(
    body: AnalyzeRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    review = db.query(Review).filter(Review.id == body.review_id).first()
    if not review:
        raise HTTPException(404, "Review not found")
    result, confidence, reasons = try_llm_analysis(review.review_text)
    review.result = result
    review.confidence = round(confidence, 3)
    review.reasons = json.dumps(reasons)
    review.analyzed = True
    db.commit()
    logger.info(f"Review {review.id} analyzed: {result} ({confidence:.0%})")
    return AnalyzeResult(review_id=review.id, result=result,
                         confidence=confidence, reasons=reasons)


# ── Stats ─────────────────────────────────────────────────────────────────────
@app.get("/stats", response_model=StatsOut)
def get_stats(db: Session = Depends(get_db)):
    total = db.query(Review).count()
    analyzed = db.query(Review).filter(Review.analyzed == True).all()
    real_c = sum(1 for r in analyzed if r.result == "Real")
    fake_c = sum(1 for r in analyzed if r.result == "Fake")
    an = len(analyzed)
    avg_conf = round(sum(r.confidence or 0 for r in analyzed) / an, 3) if an else 0

    by_cat = {}
    for cat in ["restaurant", "hotel", "tourist"]:
        place_ids = [p.id for p in db.query(Place).filter(Place.category == cat).all()]
        cat_reviews = db.query(Review).filter(Review.place_id.in_(place_ids)).all()
        cat_analyzed = [r for r in cat_reviews if r.analyzed]
        by_cat[cat] = {
            "total": len(cat_reviews),
            "real": sum(1 for r in cat_analyzed if r.result == "Real"),
            "fake": sum(1 for r in cat_analyzed if r.result == "Fake"),
        }

    return StatsOut(
        total_reviews=total, analyzed_reviews=an,
        real_count=real_c, fake_count=fake_c,
        real_pct=round(real_c / an * 100, 1) if an else 0,
        fake_pct=round(fake_c / an * 100, 1) if an else 0,
        avg_confidence=avg_conf, by_category=by_cat,
    )


@app.get("/health")
def health():
    return {"status": "ok", "service": "AI City Guide API"}
