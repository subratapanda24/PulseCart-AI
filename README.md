# PulseCart AI

PulseCart AI is a customer feedback intelligence dashboard that turns reviews into sentiment labels, complaint categories and actionable recommendations. It combines a three-stage Gemini prompt pipeline with a browser dashboard and an optional local n8n workflow.

## Project Links

- **Live Dashboard:** [https://pulsecart-feedback.onrender.com/](https://pulsecart-feedback.onrender.com/)
- **GitHub Repository:** [https://github.com/subratapanda24/PulseCart-AI](https://github.com/subratapanda24/PulseCart-AI)

## System Overview

- **Feedback intake:** Accepts feedback text, customer category, product or service, date, rating and channel.
- **Sentiment analysis:** Classifies feedback as Positive, Negative, Neutral, Mixed or Sarcastic and flags rating mismatches.
- **Complaint classification:** Extracts a primary category, issue tags, severity and a concise summary.
- **Recommendations:** Suggests actions, a responsible team and whether follow-up is needed.
- **Dashboard:** Displays feedback totals, sentiment distribution, average ratings, complaint categories and follow-up records.
- **Automation:** The included n8n workflow validates a local webhook request and forwards it to the application for analysis.

## Prompt Engineering

The three prompt stages use explicit roles, contextual inputs, defined labels and JSON output formats.

| Stage | Output |
|---|---|
| Sentiment analysis | Sentiment, confidence, rating mismatch and reasoning |
| Complaint classification | Category, tags, severity and issue summary |
| Recommendation generation | Actions, owner team and follow-up flag |

The full templates are in [prompts/prompt_templates.py](prompts/prompt_templates.py). [Prompt comparisons](prompts/Prompt_Comparisons.md) document baseline examples and structured outputs. The baseline examples are illustrative; the recorded comparison outputs use offline rules rather than a controlled live Gemini experiment.

## Data and Verification

- [Sample feedback dataset](datasets/sample_ecommerce_feedback.json) contains 12 synthetic records.
- [Sentiment report](docs/Sentiment_Report.md) summarizes the recorded sample.
- [Five verification cases](datasets/test_cases_5.json) cover clear, sarcastic, mixed, ambiguous and slang responses.
- [Classification results](data/verification_results.csv) record matches for both sentiment and category on all five cases using the offline classifier.
- [Verification notes](docs/Verification_Notes.md) describe the recorded checks and their limitations.

The application labels offline results when Gemini is unavailable. A `gemini_live` mode indicates a completed model response. The five recorded cases do not establish general model accuracy.

## Submission Materials

| Material | File |
|---|---|
| Final report | [Final_Report.pdf](docs/Final_Report.pdf) |
| Demonstration video | [Demo_Video.mp4](docs/Demo_Video.mp4) |
| Workflow diagram | [Workflow_Diagram.png](docs/Workflow_Diagram.png) |
| n8n workflow | [ecommerce_feedback_workflow.json](n8n/ecommerce_feedback_workflow.json) |
| n8n editor screenshot | [n8n_Workflow_Editor.png](docs/n8n_Workflow_Editor.png) |
| Demo narration | [Demo_Transcript.md](docs/Demo_Transcript.md) |

The video shows the public dashboard and a saved n8n webhook record. The n8n workflow runs locally; the public Render service runs the application pipeline directly.

## Architecture

Feedback form or local webhook → Python application → Sentiment prompt → Classification prompt → Recommendation prompt → JSON store → Dashboard

The application uses Python, HTML, CSS and JavaScript. Gemini provides model analysis when configured and reachable. Render hosts the web service, and GitHub stores the source and submission materials. The public demo is intended for synthetic feedback; hosted file storage may reset when the service restarts.
