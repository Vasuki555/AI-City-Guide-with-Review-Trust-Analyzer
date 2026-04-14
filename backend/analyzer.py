"""
AI Review Analyzer — ML-based fake review detection.
Falls back gracefully if optional LLM keys are not set.
"""
import re, string, json, logging
from typing import Dict, List, Tuple
from textblob import TextBlob

logger = logging.getLogger(__name__)

# ── Heuristic feature extraction ─────────────────────────────────────────────

def _features(text: str) -> Dict:
    words = text.lower().split()
    wc = len(words)
    unique = set(words)
    redundancy = 1 - (len(unique) / wc) if wc else 0

    exclamations = text.count("!")
    caps_ratio = sum(1 for c in text if c.isupper()) / len(text) if text else 0

    generic = ["best ever", "must buy", "highly recommend", "love it", "amazing",
               "five stars", "perfect", "buy now", "don't miss", "cheap", "great product",
               "awesome", "fantastic", "wonderful", "excellent", "superb"]
    generic_hits = sum(1 for p in generic if p in text.lower())

    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    subjectivity = blob.sentiment.subjectivity

    sentences = re.split(r"[.!?]+", text.strip())
    sent_count = max(1, len([s for s in sentences if s.strip()]))
    avg_sent_len = wc / sent_count

    specific_details = bool(re.search(r"\b(room \d+|table|waiter|chef|dish|price|₹|\$|floor|view|staff)\b", text.lower()))

    return {
        "word_count": wc,
        "redundancy": redundancy,
        "exclamations": exclamations,
        "caps_ratio": caps_ratio,
        "generic_hits": generic_hits,
        "polarity": polarity,
        "subjectivity": subjectivity,
        "avg_sent_len": avg_sent_len,
        "has_specific_details": specific_details,
    }


def analyze_review(text: str) -> Tuple[str, float, List[str]]:
    """
    Returns (result, confidence, reasons).
    result = 'Real' or 'Fake'
    confidence = 0.0 – 1.0
    """
    f = _features(text)
    reasons: List[str] = []
    fake_score = 0.0

    # ── Fake signals ──────────────────────────────────────────────────────────
    if f["redundancy"] > 0.35:
        fake_score += 0.25
        reasons.append("High word repetition — a common pattern in fake reviews.")

    if f["generic_hits"] >= 2:
        fake_score += 0.20
        reasons.append(f"Contains {f['generic_hits']} generic marketing phrases (e.g. 'best ever', 'must buy').")

    if f["exclamations"] > 3:
        fake_score += 0.15
        reasons.append(f"Excessive exclamation marks ({f['exclamations']}) suggest emotional exaggeration.")

    if f["caps_ratio"] > 0.15:
        fake_score += 0.10
        reasons.append("Unusual amount of capitalization detected.")

    if f["subjectivity"] > 0.85:
        fake_score += 0.15
        reasons.append("Extremely high subjectivity — lacks objective observations.")

    if f["word_count"] < 8:
        fake_score += 0.20
        reasons.append("Review is too short to contain meaningful information.")

    if f["avg_sent_len"] < 4:
        fake_score += 0.10
        reasons.append("Very short sentences — typical of low-effort fake reviews.")

    # ── Real signals ──────────────────────────────────────────────────────────
    real_reasons: List[str] = []

    if f["has_specific_details"]:
        fake_score -= 0.20
        real_reasons.append("Contains specific details (staff, price, room, dish) — sign of genuine experience.")

    if f["word_count"] >= 30:
        fake_score -= 0.10
        real_reasons.append("Detailed review with sufficient length.")

    if f["redundancy"] < 0.15:
        fake_score -= 0.10
        real_reasons.append("Diverse vocabulary — no suspicious repetition.")

    if -0.3 < f["polarity"] < 0.7 and f["subjectivity"] < 0.7:
        fake_score -= 0.10
        real_reasons.append("Balanced tone — neither overly positive nor negative.")

    fake_score = max(0.0, min(1.0, fake_score))

    if fake_score >= 0.40:
        result = "Fake"
        confidence = round(0.50 + fake_score * 0.50, 3)
        all_reasons = reasons if reasons else ["Suspicious language patterns detected."]
    else:
        result = "Real"
        confidence = round(0.55 + (1 - fake_score) * 0.40, 3)
        all_reasons = real_reasons if real_reasons else ["No suspicious patterns detected."]

    confidence = min(confidence, 0.99)
    return result, confidence, all_reasons


def try_llm_analysis(text: str) -> Tuple[str, float, List[str]]:
    """Try OpenAI/Gemini if keys are configured, else fall back to ML."""
    from backend.config import get_settings
    s = get_settings()

    prompt = (
        'You are a Fake Review Detection AI.\n'
        'Analyze the review based on: language authenticity, emotional exaggeration, '
        'specific details, promotional tone.\n'
        'Return ONLY valid JSON: {"result":"Fake or Real","confidence":0.0-1.0,"reasons":["..."]}\n\n'
        f'Review: "{text}"'
    )

    if s.openai_api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=s.openai_api_key)
            resp = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200, temperature=0.2,
            )
            data = json.loads(resp.choices[0].message.content.strip())
            return data["result"], float(data["confidence"]), data["reasons"]
        except Exception as e:
            logger.warning(f"OpenAI failed: {e}, falling back to ML")

    if s.gemini_api_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=s.gemini_api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            resp = model.generate_content(prompt)
            data = json.loads(resp.text.strip())
            return data["result"], float(data["confidence"]), data["reasons"]
        except Exception as e:
            logger.warning(f"Gemini failed: {e}, falling back to ML")

    return analyze_review(text)
