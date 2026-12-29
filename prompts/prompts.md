# Prompt Engineering & Output Comparisons (Case Study 41)

This document describes the three engineered prompts and illustrative V1/V2 output comparisons. These examples are not measured live model responses. See `Prompt_Comparisons.md` for the full templates and recorded offline outputs, and `../data/verification_results.csv` for the five case results.

---

## Prompt 1: Sentiment Analysis (Sarcasm & Mismatch Aware)

### V1 (Baseline)
> Classify the sentiment of this review as Positive, Negative, or Neutral: `{feedback_text}`

### V2 (Engineered Structured Prompt)
- Includes all 5 context fields (`feedback_text`, `customer_category`, `product_or_service`, `date`, `rating`).
- Explicitly instructs Gemini to check for **sarcasm**, **mixed sentiment**, **unclear phrasing**, and **rating-vs-text mismatches**.
- Enforces strict JSON output (`sentiment`, `confidence`, `rating_mismatch`, `reasoning`).

### Output Comparison
- **Test Input**: *"Oh awesome, my 'express' 2-day order arrived 9 days late with a crushed box. Truly world-class logistics!"* (Rating: `5/5`)
- **V1 Output**: `Positive` *(Failed: took "awesome" and "world-class" literally)*
- **V2 Output**: `Sarcastic` (`confidence: 0.96`, `rating_mismatch: true`)

---

## Prompt 2: Complaint Classification & Issue Extraction

### V1 (Baseline)
> What is the customer complaining about in this text? `{feedback_text}`

### V2 (Engineered Structured Prompt)
- Maps complaints into a fixed taxonomy (`Delivery & Logistics`, `Product Quality`, `Sizing & Fit`, `Packaging & Damage`, `Payment & Checkout`, `Returns & Refunds`, `Customer Support`, `Pricing & Value`, `No Complaint / Praise`).
- Extracts `issue_tags`, `severity` (`Low`, `Medium`, `High`, `None`), and a 1-sentence `issue_summary`.

### Output Comparison
- **Test Input**: *"The wireless earbuds sound crisp and battery lasts all day, but the charging case hinge feels flimsy and broke after a week."*
- **V1 Output**: Unstructured prose sentence.
- **V2 Output**: `complaint_category: "Product Quality"`, `issue_tags: ["flimsy hinge", "broken charging case"]`, `severity: "High"`.

---

## Prompt 3: Recommendation Generation

### V1 (Baseline)
> Give a suggestion to fix this customer complaint: `{feedback_text}`

### V2 (Engineered Structured Prompt)
- Uses the upstream `sentiment`, `complaint_category`, `severity`, and `customer_category` to tailor recommendations.
- Outputs concrete action items, `owner_team`, and `needs_followup` boolean for automated dashboard routing.

### Output Comparison
- **Test Input**: *"Tried applying my VIP 20% promo code at checkout three times and it kept charging full price."*
- **V1 Output**: *"Fix the promo code bug on the website."*
- **V2 Output**: `recommendations: ["Audit VIP promo code validation in checkout cart state", "Issue proactive 20% credit to affected VIP customer"]`, `owner_team: "Checkout Engineering"`, `needs_followup: true`.

---

## Error & Bias Evaluation
1. **Sarcasm Bias**: Standard sentiment models over-rely on positive adjectives (*"great"*, *"amazing"*). V2 mitigates this by cross-checking star ratings and negative event phrases (*"late"*, *"crushed"*).
2. **Slang & Cultural Phrasing**: Terms like *"sick"*, *"mid"*, or *"no cap"* can be misclassified as negative or neutral without context.
3. **Rating-Text Contradiction**: Customers sometimes accidentally click 1-star while writing *"Love it!"* or 5-star while complaining. Flagging `rating_mismatch: true` prevents skewed KPIs.
