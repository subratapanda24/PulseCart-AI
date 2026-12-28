"""Three-stage Gemini AI pipeline for PulseCart."""

import json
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
    return json.loads(cleaned)


def call_gemini(prompt: str, api_key: str, model: str = "gemini-3.5-flash-lite") -> dict:
    """Call Gemini generateContent REST API and parse JSON response."""
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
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
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    text = body["candidates"][0]["content"]["parts"][0]["text"]
    return _extract_json(text)


def _heuristic_fallback(item: dict) -> dict:
    """Deterministic fallback when GEMINI_API_KEY is not configured."""
    text = item.get("feedback_text", "")
    lower = text.lower()
    rating = int(item.get("rating", 3) or 3)
    product = item.get("product_or_service", "General")

    sarcasm_cues = ["world-class", "oh awesome", "best ever", "truly", "9 days late", "crushed box"]
    slang_positive = ["sick", "hits different", "lowkey", "fire", "amazing", "comfortable", "clean", "super warm"]
    neg_cues = [
        "broken", "snapped", "flimsy", "disconnected", "charging full price",
        "haven't received", "refund", "defective", "inaccurate", "leaked",
        "crushed", "late", "okayish", "expected better", "cost $8"
    ]

    has_sarcasm = any(c in lower for c in sarcasm_cues) and any(n in lower for n in ["late", "crushed", "broken"])
    has_pos = any(p in lower for p in slang_positive + ["great", "crisp", "fast shipping", "polite", "early", "fine"])
    has_neg = any(n in lower for n in neg_cues)

    if has_sarcasm:
        sentiment = "Sarcastic"
        confidence = 0.94
        rating_mismatch = rating >= 4
        reasoning = "Detected ironic praise paired with concrete logistics/packaging failures."
    elif has_pos and has_neg:
        sentiment = "Mixed"
        confidence = 0.89
        rating_mismatch = False
        reasoning = "Feedback expresses clear praise alongside a specific product or packaging complaint."
    elif has_neg and not has_pos:
        sentiment = "Negative"
        confidence = 0.91
        rating_mismatch = rating >= 4
        reasoning = "Feedback reports unresolved product, checkout, or value dissatisfaction."
    elif has_pos and not has_neg:
        sentiment = "Positive"
        confidence = 0.93
        rating_mismatch = rating <= 2
        reasoning = "Feedback expresses satisfaction with product quality or delivery."
    else:
        sentiment = "Neutral"
        confidence = 0.78
        rating_mismatch = False
        reasoning = "Feedback is brief or neutral without strong positive or negative indicators."

    # Complaint classification
    if any(k in lower for k in ["late", "delivery", "courier", "shipping", "transit", "box", "leaked", "bubble wrap"]):
        if "leaked" in lower or "bubble wrap" in lower or "dented" in lower or "crushed" in lower:
            category = "Packaging & Damage" if "leaked" in lower or "dented" in lower else "Delivery & Logistics"
        else:
            category = "Delivery & Logistics"
        tags = [t for t in ["late delivery", "crushed box", "leaked packaging", "transit damage"] if any(w in lower for w in t.split())] or ["delivery issue"]
        severity = "High" if rating <= 2 or has_sarcasm else "Medium"
        summary = f"Customer reported delivery or packaging issues for {product}."
        owner = "Logistics & Fulfillment"
        recs = [
            "Audit carrier SLA adherence and protective packaging standards for fragile/express items.",
            "Trigger automated delay/damage apology credit for affected orders."
        ]
    elif any(k in lower for k in ["promo", "checkout", "charging full price", "payment"]):
        category = "Payment & Checkout"
        tags = ["promo code bug", "support disconnect"]
        severity = "High"
        summary = "Promo code failed at checkout and support chat disconnected."
        owner = "Checkout Engineering"
        recs = [
            "Fix promo code validation in cart state prior to payment capture.",
            "Issue proactive discount refund to the customer."
        ]
    elif any(k in lower for k in ["refund", "returned", "inspecting"]):
        category = "Returns & Refunds"
        tags = ["delayed refund", "stuck status"]
        severity = "High"
        summary = "Return refund delayed beyond 14 days with status stuck on Inspecting."
        owner = "Returns Operations"
        recs = [
            "Automate instant refund release once return carrier scan is confirmed.",
            "Escalate overdue VIP return tickets after 5 business days."
        ]
    elif any(k in lower for k in ["size", "xs", "fit"]):
        category = "Sizing & Fit"
        tags = ["inaccurate size chart", "return fee"]
        severity = "Medium"
        summary = "Garment runs significantly smaller than size chart; customer objects to return fee."
        owner = "Merchandising & Sizing"
        recs = [
            "Update product page size chart with verified garment measurements and fit notes.",
            "Waive return shipping fees when customers select 'Size didn't match chart'."
        ]
    elif any(k in lower for k in ["snapped", "flimsy", "hinge", "defective"]):
        category = "Product Quality"
        tags = ["hardware defect", "flimsy hinge"]
        severity = "High"
        summary = "Hardware component failed within one week despite good core performance."
        owner = "Product QA"
        recs = [
            "Inspect supplier batch for hinge durability and reinforce QC sampling.",
            "Offer hassle-free replacement unit to retain first-time buyer."
        ]
    elif any(k in lower for k in ["okayish", "expected better", "price"]):
        category = "Pricing & Value"
        tags = ["unclear feedback", "value mismatch"]
        severity = "Medium"
        summary = "Vague dissatisfaction citing price-to-value expectations."
        owner = "Product Marketing"
        recs = [
            "Send a 1-click follow-up survey to clarify which feature fell short.",
            "Review product description clarity against price tier."
        ]
    else:
        category = "No Complaint / Praise"
        tags = ["satisfied customer"]
        severity = "None"
        summary = f"Positive customer experience reported for {product}."
        owner = "Customer Advocacy"
        recs = [
            "Invite customer to join referral/loyalty program.",
            "Feature verified review on product page."
        ]

    return {
        "sentiment": sentiment,
        "confidence": confidence,
        "rating_mismatch": rating_mismatch,
        "reasoning": reasoning,
        "complaint_category": category,
        "issue_tags": tags[:3],
        "severity": severity,
        "issue_summary": summary,
        "recommendations": recs,
        "owner_team": owner,
        "needs_followup": severity in ("High", "Medium") or sentiment in ("Negative", "Sarcastic"),
        "analysis_mode": "demo_fallback",
    }


def analyze_feedback(item: dict) -> dict:
    """Run the 3-prompt Gemini pipeline on a single feedback item."""
    load_env()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"

    if not api_key or api_key == "your_gemini_api_key_here":
        result = _heuristic_fallback(item)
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

        return {
            **item,
            "sentiment": s_res.get("sentiment", "Neutral"),
            "confidence": float(s_res.get("confidence", 0.85)),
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
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, json.JSONDecodeError) as exc:
        fallback = _heuristic_fallback(item)
        fallback["analysis_mode"] = f"demo_fallback (gemini_error: {type(exc).__name__})"
        return {**item, **fallback}
