"""Prompt templates for Case Study 41: AI-Based Customer Feedback & Sentiment Analysis System."""

SENTIMENT_PROMPT_V2 = """You are an expert E-Commerce Customer Feedback Sentiment Analyst.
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
}}"""

COMPLAINT_CLASSIFICATION_PROMPT_V2 = """You are an E-Commerce Operations & Quality Assurance Classifier.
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
}}"""

RECOMMENDATION_PROMPT_V2 = """You are a Senior E-Commerce Customer Experience Strategist.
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
}}"""

PROMPT_COMPARISONS = [
    {
        "id": "prompt-1",
        "name": "Prompt 1: Sentiment Analysis (Zero-Shot vs. Few-Shot / Edge-Aware)",
        "v1_prompt": "Classify the sentiment of this review as Positive, Negative, or Neutral: '{feedback_text}'",
        "v2_prompt": SENTIMENT_PROMPT_V2,
        "sample_input": "Oh awesome, my 'express' 2-day order arrived 9 days late with a crushed box. Truly world-class logistics! (Rating: 5/5)",
        "v1_output": "Positive (Mistakenly reads 'awesome' and 'world-class' literally, ignores sarcasm and late delivery).",
        "v2_output": "Sarcastic (Confidence: 0.96, rating_mismatch: true — detects irony between 'world-class' and 9-day delay + crushed box)."
    },
    {
        "id": "prompt-2",
        "name": "Prompt 2: Complaint Classification & Extraction",
        "v1_prompt": "What is the customer complaining about in this text? '{feedback_text}'",
        "v2_prompt": COMPLAINT_CLASSIFICATION_PROMPT_V2,
        "sample_input": "The wireless earbuds sound crisp and battery lasts all day, but the charging case hinge feels flimsy and broke after a week.",
        "v1_output": "The customer says the earbuds sound good but the charging case hinge broke.",
        "v2_output": "Category: Product Quality | Tags: ['flimsy hinge', 'broken charging case'] | Severity: High | Summary: Audio quality praised, but charging case hardware failed within one week."
    },
    {
        "id": "prompt-3",
        "name": "Prompt 3: Actionable Recommendation Generation",
        "v1_prompt": "Give a suggestion to fix this customer complaint: '{feedback_text}'",
        "v2_prompt": RECOMMENDATION_PROMPT_V2,
        "sample_input": "Tried applying my VIP 20% promo code at checkout three times and it kept charging full price.",
        "v1_output": "Fix the promo code bug on the website.",
        "v2_output": "Recommendations: ['Audit VIP promo code validation in checkout cart state before payment capture', 'Issue proactive 20% refund credit to affected VIP customer'] | Owner: Checkout Engineering | Follow-up: true"
    }
]
