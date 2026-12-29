"""CLI validation script for the 5 Case Study 41 test cases."""

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from app.gemini_pipeline import analyze_feedback  # noqa: E402


def main():
    cases = json.loads((ROOT_DIR / "datasets" / "test_cases_5.json").read_text(encoding="utf-8"))
    passed = 0
    print("=" * 72)
    print("CASE STUDY 41 — 5 TEST CASES VERIFICATION")
    print("=" * 72)
    for tc in cases:
        res = analyze_feedback(tc)
        sentiment_ok = res.get("sentiment") == tc.get("expected_sentiment")
        category_ok = res.get("complaint_category") == tc.get("expected_complaint_category")
        ok = sentiment_ok and category_ok
        if ok:
            passed += 1
        status = "PASS" if ok else "FAIL"
        print(
            f"[{status}] {tc['test_case_id']} ({tc['category']}): "
            f"Expected={tc['expected_sentiment']} | Predicted={res.get('sentiment')} | "
            f"Category={tc.get('expected_complaint_category')} / {res.get('complaint_category')} | "
            f"Sentiment match={sentiment_ok} | Category match={category_ok} | Mode={res.get('analysis_mode')}"
        )
    print("-" * 72)
    print(f"Total Passed: {passed}/{len(cases)} ({round(passed / len(cases) * 100, 1)}%)")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
