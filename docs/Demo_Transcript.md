# Demo narration

## 01 / Dashboard overview

PulseCart organizes customer feedback into sentiment, recurring issues and follow-up actions. This dashboard starts with twelve sample reviews. The figures are calculated from the saved records.

## 02 / Enter feedback

In Analyze Feedback, enter the comment, customer category, product, date and rating. The channel records where the feedback came from.

## 03 / Review the analysis

The app returns a sentiment, an issue category, a summary and a suggested action. This recording uses offline rules because the Gemini connection was unavailable. With a working API key and network, the same screen uses the three Gemini prompts.

## 04 / Dashboard updates

The new analysis is saved and the dashboard updates automatically. The total increases to thirteen. The charts and action queue are generated from the stored feedback.

## 05 / Follow-up queue

The queue lets a reviewer inspect individual comments, search records, and mark follow-up actions resolved. The original feedback remains available for review.

## 06 / Prompt comparisons

The Prompt Lab compares a simple baseline with structured instructions for sentiment, complaint classification, and recommendations. These comparisons are illustrative examples. The report contains the full prompt templates.

## 07 / Verify five cases

The test suite checks five examples: clear praise, sarcasm, mixed sentiment, ambiguous wording and slang. Here the results are from the offline classifier. The saved validation file also compares the expected and actual issue categories.

## 08 / Local n8n workflow

The local n eight n workflow accepts a webhook, validates the fields, calls the app analysis endpoint and returns the result. We verified that a synthetic submission reached the dashboard using offline analysis.

## 09 / Workflow and conclusion

The workflow starts with feedback, passes through sentiment, classification and recommendation prompts, then saves the analysis to the dashboard. The optional n8n webhook can trigger the same pipeline. Review uncertain results before acting on them.

