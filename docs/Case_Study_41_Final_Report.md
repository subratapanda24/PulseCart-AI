# Case Study 41: AI-Based Customer Feedback & Sentiment Analysis

## Objective

Organize customer feedback into sentiment, issue categories, summaries and actionable recommendations.

## Implementation

PulseCart accepts feedback text, customer category, product or service, date and rating. The app runs three prompt stages through Gemini when configured and reachable. Offline rules provide a clearly labeled demonstration mode. The app saves records and refreshes the dashboard and follow-up queue.

## Evidence

See Sentiment_Report.md for counts, ../prompts/Prompt_Comparisons.md for the three prompts and examples, and ../data/verification_results.csv for the five recorded cases. The results use offline rules. Baseline examples are illustrative.

## Automation

The optional n8n webhook validates fields and calls the app analysis endpoint. See workflow_diagram.md and n8n/README_N8N.md for the flow and setup.

## Limitations

Live Gemini access failed due to DNS resolution in the preparation environment. The n8n webhook was verified locally with offline analysis. Keyword rules can misread sarcasm, slang and ambiguity; review results manually. Five cases do not establish general accuracy.

## Submission

The six page Final_Report.pdf and narrated Demo_Video.mp4 accompany this source folder.
