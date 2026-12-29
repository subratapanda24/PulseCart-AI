"""Zero-dependency HTTP server for PulseCart Dashboard & n8n Webhook."""

import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import threading
import time
import uuid
from collections import deque
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT_DIR = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
DATA_DIR = Path(os.environ.get("DATA_DIR", ROOT_DIR / "data"))
STORE_PATH = DATA_DIR / "analyzed_feedback.json"
SEED_PATH = ROOT_DIR / "data" / "analyzed_feedback.json"
PRODUCTION = os.environ.get("APP_MODE", "local").lower() == "production"
STORE_LOCK = threading.RLock()
RATE_LOCK = threading.Lock()
RATE_EVENTS = deque()
SAMPLE_PATH = ROOT_DIR / "datasets" / "sample_ecommerce_feedback.json"
TEST_CASES_PATH = ROOT_DIR / "datasets" / "test_cases_5.json"

sys.path.insert(0, str(ROOT_DIR))
from app.gemini_pipeline import analyze_feedback, load_env  # noqa: E402
from prompts.prompt_templates import PROMPT_COMPARISONS  # noqa: E402


def _ensure_store() -> list:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if STORE_PATH.exists():
        return json.loads(STORE_PATH.read_text(encoding="utf-8"))
    if SEED_PATH.exists() and SEED_PATH.resolve() != STORE_PATH.resolve():
        items = json.loads(SEED_PATH.read_text(encoding="utf-8"))
        _save_store(items)
        return items
    raw_items = json.loads(SAMPLE_PATH.read_text(encoding="utf-8"))
    analyzed = []
    for idx, item in enumerate(raw_items):
        res = analyze_feedback(item)
        res["resolved"] = idx in (0, 7, 9)
        res["source"] = res.get("channel", "Product Review")
        analyzed.append(res)
    STORE_PATH.write_text(json.dumps(analyzed, indent=2), encoding="utf-8")
    return analyzed


def _save_store(items: list):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    temp = STORE_PATH.with_suffix(".tmp")
    temp.write_text(json.dumps(items, indent=2), encoding="utf-8")
    temp.replace(STORE_PATH)


def _append_record(item):
    with STORE_LOCK:
        items = _ensure_store()
        items.insert(0, item)
        _save_store(items[:500] if PRODUCTION else items)


def _allow_analysis():
    # Limit the total number of requests that can consume the shared API quota.
    now = time.monotonic()
    with RATE_LOCK:
        while RATE_EVENTS and now - RATE_EVENTS[0] >= 3600:
            RATE_EVENTS.popleft()
        if len(RATE_EVENTS) >= 30:
            return False
        RATE_EVENTS.append(now)
        return True


def _compute_dashboard_payload(items: list) -> dict:
    total = len(items)
    sentiment_counts = {"Positive": 0, "Negative": 0, "Neutral": 0, "Mixed": 0, "Sarcastic": 0}
    category_counts = {}
    customer_counts = {}
    tag_counts = {}
    rating_sum = 0
    resolved_count = 0
    followup_count = 0
    mismatch_count = 0

    for it in items:
        s = it.get("sentiment", "Neutral")
        sentiment_counts[s] = sentiment_counts.get(s, 0) + 1
        cat = it.get("complaint_category", "No Complaint / Praise")
        category_counts[cat] = category_counts.get(cat, 0) + 1
        cust = it.get("customer_category", "General")
        customer_counts[cust] = customer_counts.get(cust, 0) + 1
        for tag in it.get("issue_tags", []):
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        rating_sum += float(it.get("rating", 3) or 3)
        if it.get("resolved"):
            resolved_count += 1
        if it.get("needs_followup") and not it.get("resolved"):
            followup_count += 1
        if it.get("rating_mismatch"):
            mismatch_count += 1

    # Weighted sentiment score out of 100
    score_map = {"Positive": 100, "Neutral": 60, "Mixed": 48, "Negative": 15, "Sarcastic": 10}
    sentiment_score = round(
        sum(score_map.get(it.get("sentiment", "Neutral"), 50) for it in items) / max(total, 1)
    )
    avg_rating = round(rating_sum / max(total, 1), 2)

    load_env()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    gemini_configured = bool(api_key and api_key != "your_gemini_api_key_here")

    return {
        "items": items,
        "kpis": {
            "total_feedback": total,
            "avg_rating": avg_rating,
            "sentiment_score": sentiment_score,
            "needs_followup": followup_count,
            "resolved_count": resolved_count,
            "mismatch_count": mismatch_count,
        },
        "breakdowns": {
            "sentiments": sentiment_counts,
            "complaints": dict(sorted(category_counts.items(), key=lambda x: -x[1])),
            "customers": dict(sorted(customer_counts.items(), key=lambda x: -x[1])),
            "top_tags": dict(sorted(tag_counts.items(), key=lambda x: -x[1])[:8]),
        },
        "config": {
            "gemini_configured": gemini_configured,
            "gemini_model": os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            "production": PRODUCTION,
            "n8n_webhook_url": os.environ.get("DASHBOARD_N8N_WEBHOOK_URL", "http://localhost:5678/webhook/ecommerce-feedback"),
        },
    }


class CaseStudyHandler(BaseHTTPRequestHandler):
    def _send_json(self, data: dict, status: int = 200):
        raw = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length <= 0 or length > 20000:
                return {}
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            return body if isinstance(body, dict) else {}
        except (ValueError, UnicodeDecodeError):
            return {}

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/feedback":
            items = _ensure_store()
            return self._send_json(_compute_dashboard_payload(items))

        if path == "/api/prompts":
            return self._send_json({"prompts": PROMPT_COMPARISONS})

        if path == "/api/health":
            return self._send_json({"ok": True, "service": "PulseCart API"})

        # Serve static files
        rel = "index.html" if path == "/" else path.lstrip("/")
        target = (STATIC_DIR / rel).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            target = STATIC_DIR / "index.html"

        mime, _ = mimetypes.guess_type(str(target))
        content = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if PRODUCTION and path not in ("/api/analyze", "/api/run-test-cases"):
            return self._send_json({"error": "This action is available in the local project only."}, 403)

        if path == "/api/analyze":
            body = self._read_json_body()
            if PRODUCTION and not _allow_analysis():
                return self._send_json({"error": "Demo analysis limit reached. Please try again later."}, 429)
            new_id = "FB-" + uuid.uuid4().hex[:10]
            if PRODUCTION and body.get("via_n8n"):
                return self._send_json({"error": "Use the n8n workflow locally."}, 403)
            try:
                rating = int(body.get("rating", 3))
                fields = [body.get("feedback_text", ""), body.get("customer_category", "First-Time Buyer"),
                          body.get("product_or_service", "Consumer Electronics"), body.get("date", ""),
                          body.get("channel", "Online Form")]
                if not 1 <= rating <= 5 or not all(isinstance(v, str) for v in fields) or len(fields[0]) > 3000 or any(len(v) > 150 for v in fields[1:]):
                    raise ValueError
            except (TypeError, ValueError):
                return self._send_json({"error": "Invalid feedback fields or rating."}, 400)
            entry = {
                "id": new_id,
                "feedback_text": body.get("feedback_text", "").strip(),
                "customer_category": body.get("customer_category", "First-Time Buyer"),
                "product_or_service": body.get("product_or_service", "Consumer Electronics"),
                "date": body.get("date") or datetime.now().strftime("%Y-%m-%d"),
                "rating": rating,
                "channel": body.get("channel", "Online Form"),
            }
            if not entry["feedback_text"]:
                return self._send_json({"error": "feedback_text is required"}, status=400)

            use_n8n = bool(body.get("via_n8n", False))
            if use_n8n:
                load_env()
                n8n_url = os.environ.get("DASHBOARD_N8N_WEBHOOK_URL", "http://localhost:5678/webhook/ecommerce-feedback")
                try:
                    req = urllib.request.Request(
                        n8n_url,
                        data=json.dumps(entry).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=120) as resp:
                        n8n_res = json.loads(resp.read().decode("utf-8"))
                    return self._send_json({"ok": True, "via": "n8n", "n8n_response": n8n_res})
                except Exception as exc:
                    return self._send_json(
                        {"error": f"Could not reach local n8n at {n8n_url}: {exc}"},
                        status=502,
                    )

            analyzed = analyze_feedback(entry)
            analyzed["resolved"] = False
            analyzed["source"] = entry["channel"]
            _append_record(analyzed)
            return self._send_json({"ok": True, "item": analyzed})

        if path == "/api/webhook/n8n":
            body = self._read_json_body()
            items = _ensure_store()
            new_id = body.get("id") or f"N8N-{1001 + len(items)}"
            entry = {
                "id": new_id,
                "feedback_text": body.get("feedback_text", ""),
                "customer_category": body.get("customer_category", "General"),
                "product_or_service": body.get("product_or_service", "E-Commerce"),
                "date": body.get("date") or datetime.now().strftime("%Y-%m-%d"),
                "rating": int(body.get("rating", 3) or 3),
                "channel": body.get("channel", "n8n Automation"),
                "source": "n8n Workflow",
                "sentiment": body.get("sentiment", "Neutral"),
                "confidence": float(body.get("confidence", 0.9)),
                "rating_mismatch": bool(body.get("rating_mismatch", False)),
                "reasoning": body.get("reasoning", "Analyzed via local n8n Gemini workflow."),
                "complaint_category": body.get("complaint_category", "No Complaint / Praise"),
                "issue_tags": body.get("issue_tags", []),
                "severity": body.get("severity", "None"),
                "issue_summary": body.get("issue_summary", ""),
                "recommendations": body.get("recommendations", []),
                "owner_team": body.get("owner_team", "Customer Experience"),
                "needs_followup": bool(body.get("needs_followup", False)),
                "resolved": False,
                "analysis_mode": "n8n_gemini_webhook",
            }
            items.insert(0, entry)
            _save_store(items)
            return self._send_json({"ok": True, "stored_id": new_id})

        if path.startswith("/api/feedback/") and path.endswith("/resolve"):
            parts = path.strip("/").split("/")
            fb_id = parts[2] if len(parts) >= 4 else ""
            items = _ensure_store()
            for it in items:
                if it.get("id") == fb_id:
                    it["resolved"] = not bool(it.get("resolved", False))
                    _save_store(items)
                    return self._send_json({"ok": True, "item": it})
            return self._send_json({"error": "Feedback ID not found"}, status=404)

        if path == "/api/run-test-cases":
            if PRODUCTION:
                results = json.loads((ROOT_DIR / "data/test_results.json").read_text(encoding="utf-8"))
                results = [{**t, "predicted_sentiment": t["actual_sentiment"],
                            "predicted_category": t["actual_category"],
                            "reasoning": "Recorded offline result.",
                            "passed": t["sentiment_pass"] and t["category_pass"]} for t in results]
                passed = sum(t["passed"] for t in results)
                return self._send_json({"total": len(results), "passed": passed,
                    "accuracy_pct": round(100 * passed / max(len(results), 1), 1), "results": results})
            cases = json.loads(TEST_CASES_PATH.read_text(encoding="utf-8"))
            results = []
            passed = 0
            for tc in cases:
                out = analyze_feedback(tc)
                sent_match = out.get("sentiment") == tc.get("expected_sentiment")
                cat_match = out.get("complaint_category") == tc.get("expected_complaint_category")
                if sent_match and cat_match:
                    passed += 1
                results.append({
                    **tc,
                    "predicted_sentiment": out.get("sentiment"),
                    "predicted_category": out.get("complaint_category"),
                    "confidence": out.get("confidence"),
                    "rating_mismatch": out.get("rating_mismatch"),
                    "reasoning": out.get("reasoning"),
                    "recommendations": out.get("recommendations"),
                    "analysis_mode": out.get("analysis_mode"),
                    "sentiment_pass": sent_match,
                    "category_pass": cat_match,
                    "passed": sent_match and cat_match,
                })
            return self._send_json({
                "total": len(cases),
                "passed": passed,
                "accuracy_pct": round((passed / max(len(cases), 1)) * 100, 1),
                "results": results,
            })

        if path == "/api/reset":
            if STORE_PATH.exists():
                STORE_PATH.unlink()
            items = _ensure_store()
            return self._send_json(_compute_dashboard_payload(items))

        return self._send_json({"error": "Not found"}, status=404)

    def log_message(self, format, *args):
        pass


def main():
    load_env()
    port = int(os.environ.get("PORT", "8000"))
    _ensure_store()
    host = os.environ.get("HOST", "127.0.0.1")
    server = ThreadingHTTPServer((host, port), CaseStudyHandler)
    print(f"PulseCart Dashboard running at http://localhost:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        server.server_close()


if __name__ == "__main__":
    main()
