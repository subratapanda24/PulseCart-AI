# Workflow diagram

```mermaid
flowchart LR
  A[Feedback form or webhook] --> B[Validate feedback]
  B --> C[App analysis endpoint]
  C --> D[Sentiment prompt]
  D --> E[Complaint classification prompt]
  E --> F[Recommendation prompt]
  F --> G[Save analysis]
  G --> H[Dashboard refresh]
  A --> N[n8n webhook]
  N --> B
  N --> C
```

The app uses Gemini when configured and reachable. Otherwise it labels results as offline rules. The n8n webhook is an optional entry point to the same app pipeline.
