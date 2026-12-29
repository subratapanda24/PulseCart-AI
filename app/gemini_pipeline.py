"""Three-stage Gemini AI pipeline for PulseCart."""

import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from prompts.prompt_templates import (  # noqa: E402
    COMPLAINT_CLASSIFICATION_PROMPT_V2,
    RECOMMENDATION_PROMPT_V2,
    SENTIMENT_PROMPT_V2,
)


def load_env():
    """Load key=value pairs from .env if present."""
    env_path = ROOT_DIR / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        cleaned = fence.group(1).strip()
    result = json.loads(cleaned)
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object")
    return result


def call_gemini(prompt: str, api_key: str, model: str = "gemini-3.5-flash-lite") -> dict:
    """Call Gemini generateContent REST API and parse JSON response."""
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "responseMimeType": "application/json",
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    text = body["candidates"][0]["content"]["parts"][0]["text"]
    return _extract_json(text)


def _heuristic_fallback(item: dict) -> dict:
    """Offline demonstration only; results are rules, not model predictions."""
    text = item.get("feedback_text", "").lower().replace("’", "'")
    rating = int(item.get("rating", 3) or 3)
    def contains(source, phrases):
        return any(re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", source) for phrase in phrases)

    positive_cues = ["great", "excellent", "love", "comfortable", "early", "crisp", "warm", "sick", "hits different", "fire", "polite", "fast shipping", "looks nice", "on time", "fair price", "helpful", "happy", "satisfied", "perfect", "clearly"]
    negative_cues = ["late", "crushed", "broke", "snapped", "flimsy", "failed", "defective", "disconnected", "inaccurate", "leaked", "leaking", "no bubble wrap", "expected better", "okayish", "snagged", "charging full price", "too expensive", "overcharged", "poor", "bad", "terrible", "unhappy", "disappointed", "no refund", "refund delayed", "not received", "still waiting", "not good", "not helpful", "not happy", "not on time", "wasn't helpful", "didn't work"]
    # A negated compliment should not also count as praise.
    positive_text = re.sub(r"\b(?:not|never|wasn't|isn't)\s+(?:very\s+)?(?:good|great|excellent|helpful|happy|satisfied|on time|polite|clearly)\b", "", text)
    positive_text = re.sub(r"\bnot late\b", "", positive_text)
    negative_text = re.sub(r"\bnot late\b", "", text)
    pos = contains(positive_text, positive_cues)
    neg = contains(negative_text, negative_cues)
    irony = neg and contains(text, ["oh awesome", "world-class", "truly world", "great job"])
    sentiment = "Sarcastic" if irony else "Mixed" if pos and neg else "Negative" if neg else "Positive" if pos else "Neutral"
    rules = [
        ("Sizing & Fit", ["size m", "size chart", "fits like"], "Merchandising", "Check the size chart against garment measurements."),
        ("Payment & Checkout", ["promo code", "checkout", "charged my card"], "Checkout Engineering", "Investigate checkout and promotion validation."),
        ("Returns & Refunds", ["refund", "returned", "returning"], "Returns Operations", "Review the return process and communicate refund progress."),
        ("Packaging & Damage", ["leaked", "bubble wrap", "dented"], "Fulfillment", "Review protective packaging for the affected products."),
        ("Delivery & Logistics", ["late", "crushed box", "delivery", "transit"], "Logistics", "Review delivery performance and carrier handling."),
        ("Product Quality", ["hinge", "snapped", "flimsy", "defective", "zipper"], "Product QA", "Inspect the affected product for durability issues."),
        ("Customer Support", ["support", "ticket"], "Customer Support", "Review support response times and unresolved tickets."),
        ("Pricing & Value", ["expected better", "price tbh"], "Product Marketing", "Ask the customer which aspect fell short of value expectations.")]
    category, owner, action = "No Complaint / Praise", "Customer Experience", "Review the feedback for opportunities to improve the customer experience."
    if neg:
        category, action = "Needs Review", "Review the specific concern with the customer before deciding on corrective action."
        for cat, cues, team, rec in rules:
            if contains(text, cues):
                category, owner, action = cat, team, rec
                break
    else:
        action = "No corrective action is indicated; consider thanking the customer." if pos else "Review the feedback if more detail is needed."
    severity = "High" if neg and rating <= 2 and category != "No Complaint / Praise" else "Medium" if category != "No Complaint / Praise" else "None"
    mismatch = (sentiment in ("Negative", "Sarcastic") and rating >= 4) or (sentiment == "Positive" and rating <= 2)
    return {"sentiment": sentiment, "confidence": 0.5, "rating_mismatch": mismatch,
        "reasoning": "Offline keyword rules matched the wording; review this result manually.",
        "complaint_category": category, "issue_tags": [] if category in ("No Complaint / Praise", "Needs Review") else [category],
        "severity": severity, "issue_summary": ("Customer expressed satisfaction; no specific complaint identified." if pos else "No specific complaint identified by offline rules.") if category == "No Complaint / Praise" else f"Potential issue: {category.lower()}.",
        "recommendations": [action], "owner_team": owner, "needs_followup": neg,
        "analysis_mode": "demo_fallback (offline rules)"}


def analyze_feedback(item: dict) -> dict:
    """Run the 3-prompt Gemini pipeline on a single feedback item."""
    load_env()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"

    if not api_key or api_key == "your_gemini_api_key_here":
        result = _heuristic_fallback(item)
        result["analysis_notice"] = "Gemini is not configured. Showing offline rules."
        return {**item, **result}

    try:
        p1 = SENTIMENT_PROMPT_V2.format(
            feedback_text=item.get("feedback_text", ""),
            customer_category=item.get("customer_category", "General"),
            product_or_service=item.get("product_or_service", "General"),
            date=item.get("date", ""),
            rating=item.get("rating", 3),
        )
        s_res = call_gemini(p1, api_key, model)

        p2 = COMPLAINT_CLASSIFICATION_PROMPT_V2.format(
            feedback_text=item.get("feedback_text", ""),
            customer_category=item.get("customer_category", "General"),
            product_or_service=item.get("product_or_service", "General"),
            rating=item.get("rating", 3),
            sentiment=s_res.get("sentiment", "Neutral"),
        )
        c_res = call_gemini(p2, api_key, model)

        p3 = RECOMMENDATION_PROMPT_V2.format(
            feedback_text=item.get("feedback_text", ""),
            customer_category=item.get("customer_category", "General"),
            product_or_service=item.get("product_or_service", "General"),
            sentiment=s_res.get("sentiment", "Neutral"),
            complaint_category=c_res.get("complaint_category", "General"),
            severity=c_res.get("severity", "Medium"),
            issue_summary=c_res.get("issue_summary", ""),
        )
        r_res = call_gemini(p3, api_key, model)

        if s_res.get("sentiment") not in ("Positive", "Negative", "Neutral", "Mixed", "Sarcastic"):
            raise ValueError("Invalid sentiment")
        confidence = float(s_res.get("confidence", 0.85))
        if not math.isfinite(confidence) or not 0 <= confidence <= 1:
            raise ValueError("Invalid confidence")
        if not isinstance(c_res.get("issue_tags", []), list) or not isinstance(r_res.get("recommendations", []), list):
            raise ValueError("Invalid analysis fields")

        return {
            **item,
            "sentiment": s_res.get("sentiment", "Neutral"),
            "confidence": confidence,
            "rating_mismatch": bool(s_res.get("rating_mismatch", False)),
            "reasoning": s_res.get("reasoning", ""),
            "complaint_category": c_res.get("complaint_category", "No Complaint / Praise"),
            "issue_tags": c_res.get("issue_tags", []),
            "severity": c_res.get("severity", "None"),
            "issue_summary": c_res.get("issue_summary", ""),
            "recommendations": r_res.get("recommendations", []),
            "owner_team": r_res.get("owner_team", "Customer Experience"),
            "needs_followup": bool(r_res.get("needs_followup", False)),
            "analysis_mode": f"gemini_live ({model})",
        }
    except urllib.error.HTTPError as exc:
        fallback = _heuristic_fallback(item)
        hints = {400: "Check the API key and request configuration.", 401: "Check the API credentials.",
                 403: "Check API key permissions and project access.", 404: "Check the configured Gemini model.",
                 429: "Check the Gemini quota or rate limit."}
        fallback["analysis_mode"] = f"demo_fallback (Gemini HTTP {exc.code})"
        fallback["analysis_notice"] = hints.get(exc.code, "Gemini could not complete the request.") + " Showing offline rules."
        return {**item, **fallback}
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, TypeError, ValueError, AttributeError) as exc:
        fallback = _heuristic_fallback(item)
        fallback["analysis_mode"] = f"demo_fallback (gemini_error: {type(exc).__name__})"
        fallback["analysis_notice"] = "Gemini could not return a usable response. Showing offline rules."
        return {**item, **fallback}
