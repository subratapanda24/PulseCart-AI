# Demo narration

## 01 / Live Render dashboard

This is PulseCart on Render. The overview summarizes the current feedback records, average rating, sentiment distribution and open actions.

## 02 / Feedback intake

The form accepts feedback text, customer category, product, date, star rating and channel. This example illustrates a mixed review with praise and a durability concern.

## 03 / Saved webhook result

The inspector opens a saved n8n webhook record. It shows the sentiment, reasoning, category and recommendations alongside the original review. This is a stored result, not a new model request.

## 04 / Follow-up queue

The queue brings individual records together for review. Search by feedback, product or category, and inspect the suggested action before deciding what to do.

## 05 / Prompt engineering

The prompt lab compares baseline and structured instructions for the three stages: sentiment, complaint classification and recommendation generation.

## 06 / Verification cases

The verification section covers five examples, including sarcasm, mixed sentiment and unclear wording. The report documents expected labels and classification results.

## 07 / Dashboard insights

The dashboard groups records into sentiment and complaint categories. Priority recommendations point reviewers toward issues that may need attention.

## 08 / Local n8n workflow

The included n8n workflow can be imported locally. The workflow receives feedback through a webhook, passes it to the application and returns the analysis. The public dashboard does not host the local n8n service.

## 09 / Workflow summary

The workflow moves from feedback intake through sentiment analysis, complaint classification and recommendations to the dashboard. Review uncertain results before acting on them.
