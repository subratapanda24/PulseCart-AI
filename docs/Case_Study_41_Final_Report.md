# Case Study 41: AI-Based Customer Feedback & Sentiment Analysis System (E-Commerce)

**Course:** AI and Prompt Engineering — School of Future Tech, ITM Skills University  
**Domain:** E-Commerce (`PulseCart AI`)  
**LLM Provider:** Google Gemini (`gemini-3.5-flash-lite`)  
**Automation Engine:** Local n8n + Automated Python Web Dashboard

---

## 1. Functional Feedback Analysis System
- **Backend & Pipeline:** `app/server.py` + `app/gemini_pipeline.py`
- **Automated Dashboard UI:** `app/static/index.html`, `styles.css`, `app.js`
- **Inputs Supported:** `feedback_text`, `customer_category`, `product_or_service`, `date`, `rating` (plus `channel`).
- **Outputs Generated:** Sentiment label, confidence score, rating-mismatch flag, AI reasoning, complaint category, issue tags, severity, issue summary, actionable recommendations, and owner team.

## 2. Three Prompts & Output Comparisons
See `prompts/prompts.md` and the **Prompt Lab** tab in the dashboard for full V1 vs. V2 comparisons:
1. **Prompt 1 (Sentiment Analysis):** Upgraded from zero-shot (`Positive/Negative/Neutral`) to sarcasm- and rating-mismatch-aware structured JSON (`Positive`, `Negative`, `Neutral`, `Mixed`, `Sarcastic`).
2. **Prompt 2 (Complaint Classification):** Maps issues to 9 e-commerce categories (`Delivery & Logistics`, `Product Quality`, `Sizing & Fit`, `Packaging & Damage`, `Payment & Checkout`, `Returns & Refunds`, `Customer Support`, `Pricing & Value`, `No Complaint / Praise`).
3. **Prompt 3 (Recommendation Generation):** Produces 1–2 concrete operational actions, `owner_team`, and `needs_followup` flag.

## 3. Sample Feedback Dataset & Sentiment Report
- **Dataset:** 12 realistic e-commerce feedback entries in `datasets/sample_ecommerce_feedback.json` across `VIP Member`, `Prime / Plus`, `Repeat Buyer`, and `First-Time Buyer`.
- **Key Findings:** Repeated complaints cluster around `Delivery & Logistics`, `Packaging & Damage`, `Payment & Checkout`, and `Returns & Refunds`.

## 4. Five Test Cases & Classification Verification
| ID | Test Category | Expected Sentiment | Verified Behavior |
|---|---|---|---|
| `TC-01` | Clear Positive | `Positive` | Correctly identifies praise for early delivery & comfort |
| `TC-02` | Sarcastic Response | `Sarcastic` | Flags irony ("world-class logistics" + 9-day delay) and `rating_mismatch: true` |
| `TC-03` | Mixed Sentiment | `Mixed` | Captures earbud audio praise alongside hinge hardware failure |
| `TC-04` | Unclear / Ambiguous | `Negative` | Handles vague phrasing ("okayish") using rating & price context |
| `TC-05` | Bias & Slang Edge | `Positive` | Avoids false negative on slang ("sick", "hits different") |

## 5. Workflow Diagram & Automated Dashboard
- **Diagram:** `docs/workflow_diagram.md`
- **n8n Workflow:** `n8n/ecommerce_feedback_workflow.json` (Webhook + Google Forms/Sheets + Gmail Trigger → Validate 5 Fields → 3 Chained Gemini Prompts → Merge JSON → Push to Dashboard `/api/webhook/n8n` + Gmail Escalation Alert).

## 6. Exporting to PDF
Open `docs/Case_Study_41_Final_Report.md` in any Markdown viewer or VS Code / browser and print/export as **PDF** for submission alongside your screen-recorded demonstration video.
