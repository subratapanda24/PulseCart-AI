# Prompt comparisons

The baseline outputs below are illustrative examples. The recorded structured pipeline outputs are from the offline rule classifier, which does not execute the prompts. To compare model performance, run both prompts with the same live model and record its responses.

## Prompt 1: Sentiment Analysis (Zero-Shot vs. Few-Shot / Edge-Aware)

Input: Oh awesome, my 'express' 2-day order arrived 9 days late with a crushed box. Truly world-class logistics!

### Baseline prompt

Classify the sentiment of this review as Positive, Negative, or Neutral: '{feedback_text}'

Illustrative baseline output: Positive (Mistakenly reads 'awesome' and 'world-class' literally, ignores sarcasm and late delivery).

### Structured prompt

~~~text
You are an expert E-Commerce Customer Feedback Sentiment Analyst.
Analyze the following customer feedback carefully, paying close attention to sarcasm, mixed emotions, unclear phrasing, and contradictions between the star rating and the written text.

Input:
- Feedback Text: "{feedback_text}"
- Customer Category: "{customer_category}"
- Product or Service: "{product_or_service}"
- Date: "{date}"
- Star Rating: {rating}/5

Instructions:
1. Classify the primary sentiment as one of: "Positive", "Negative", "Neutral", "Mixed", or "Sarcastic".
2. Detect if there is a rating-vs-text mismatch (e.g., 5-star rating with angry/sarcastic text, or 1-star rating with praise).
3. Provide a confidence score from 0.0 to 1.0.
4. Provide a 1-sentence reasoning explaining why you chose this label.

Respond ONLY with valid JSON in this exact schema:
{{
  "sentiment": "Positive | Negative | Neutral | Mixed | Sarcastic",
  "confidence": 0.95,
  "rating_mismatch": true,
  "reasoning": "..."
}}
~~~

### Observed offline pipeline output

~~~json
{
  "sentiment": "Sarcastic",
  "confidence": 0.5,
  "rating_mismatch": true,
  "reasoning": "Offline keyword rules matched the wording; review this result manually.",
  "complaint_category": "Delivery & Logistics",
  "issue_tags": [
    "Delivery & Logistics"
  ],
  "severity": "Medium",
  "issue_summary": "Feedback relates to delivery & logistics.",
  "recommendations": [
    "Review delivery performance and carrier handling."
  ],
  "owner_team": "Logistics",
  "needs_followup": true,
  "analysis_mode": "demo_fallback (offline rules)"
}
~~~

## Prompt 2: Complaint Classification & Extraction

Input: The wireless earbuds sound crisp and battery lasts all day, but the charging case hinge feels flimsy and broke after a week.

### Baseline prompt

What is the customer complaining about in this text? '{feedback_text}'

Illustrative baseline output: The customer says the earbuds sound good but the charging case hinge broke.

### Structured prompt

~~~text
You are an E-Commerce Operations & Quality Assurance Classifier.
Extract structured complaint and issue metadata from the customer feedback.

Input:
- Feedback Text: "{feedback_text}"
- Customer Category: "{customer_category}"
- Product or Service: "{product_or_service}"
- Star Rating: {rating}/5
- Detected Sentiment: "{sentiment}"

Instructions:
1. Assign a primary issue category from: "Delivery & Logistics", "Product Quality", "Sizing & Fit", "Packaging & Damage", "Payment & Checkout", "Returns & Refunds", "Customer Support", "Pricing & Value", or "No Complaint / Praise".
2. Extract 1 to 3 short issue tags (e.g., ["late delivery", "damaged box"]).
3. Assign severity: "Low", "Medium", "High", or "None".
4. Write a concise 1-sentence issue summary.

Respond ONLY with valid JSON in this exact schema:
{{
  "complaint_category": "...",
  "issue_tags": ["..."],
  "severity": "Low | Medium | High | None",
  "issue_summary": "..."
}}
~~~

### Observed offline pipeline output

~~~json
{
  "sentiment": "Mixed",
  "confidence": 0.5,
  "rating_mismatch": false,
  "reasoning": "Offline keyword rules matched the wording; review this result manually.",
  "complaint_category": "Product Quality",
  "issue_tags": [
    "Product Quality"
  ],
  "severity": "Medium",
  "issue_summary": "Feedback relates to product quality.",
  "recommendations": [
    "Inspect the affected product for durability issues."
  ],
  "owner_team": "Product QA",
  "needs_followup": true,
  "analysis_mode": "demo_fallback (offline rules)"
}
~~~

## Prompt 3: Actionable Recommendation Generation

Input: Tried applying my VIP 20% promo code at checkout three times and it kept charging full price.

### Baseline prompt

Give a suggestion to fix this customer complaint: '{feedback_text}'

Illustrative baseline output: Fix the promo code bug on the website.

### Structured prompt

~~~text
You are a Senior E-Commerce Customer Experience Strategist.
Based on the analyzed feedback, generate actionable business recommendations.

Input:
- Feedback Text: "{feedback_text}"
- Customer Category: "{customer_category}"
- Product or Service: "{product_or_service}"
- Sentiment: "{sentiment}"
- Complaint Category: "{complaint_category}"
- Severity: "{severity}"
- Issue Summary: "{issue_summary}"

Instructions:
1. Provide 1-2 specific, actionable improvement recommendations for the operations/product team.
2. Suggest the responsible team (e.g., "Logistics", "Product QA", "Support", "Checkout Engineering", "Retention").
3. Indicate whether immediate customer follow-up is needed (true/false).

Respond ONLY with valid JSON in this exact schema:
{{
  "recommendations": ["...", "..."],
  "owner_team": "...",
  "needs_followup": true
}}
~~~

### Observed offline pipeline output

~~~json
{
  "sentiment": "Negative",
  "confidence": 0.5,
  "rating_mismatch": false,
  "reasoning": "Offline keyword rules matched the wording; review this result manually.",
  "complaint_category": "Payment & Checkout",
  "issue_tags": [
    "Payment & Checkout"
  ],
  "severity": "High",
  "issue_summary": "Feedback relates to payment & checkout.",
  "recommendations": [
    "Investigate checkout and promotion validation."
  ],
  "owner_team": "Checkout Engineering",
  "needs_followup": true,
  "analysis_mode": "demo_fallback (offline rules)"
}
~~~
