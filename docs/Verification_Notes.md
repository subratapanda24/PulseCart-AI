# Verification notes

## Local app

The dashboard was opened in a browser. A new feedback entry was submitted, the analysis was displayed, and the dashboard count increased from 12 to 13. The sample store was restored to 12 records afterward.

## Five cases

The local rule classifier matched the expected sentiment and primary category for all five cases. See `data/verification_results.csv` and `data/test_results.json` for the recorded outputs. These five examples do not measure general model accuracy.

## n8n

The workflow JSON was imported into an isolated local n8n 2.49.9 instance. A synthetic POST to the published webhook returned `ok: true`, `Delivery & Logistics`, and `demo_fallback (offline rules)`. The dashboard then contained the submitted entry. The isolated instance used its legacy expression engine after the default engine failed to initialize in this environment. The test did not change the user's existing n8n instance.

## Gemini

Live requests using the existing project configuration were attempted. DNS resolution of the Google API host failed in the preparation environment, so no live model result is claimed. Configure a valid key and network access locally to verify the live path. The app shows the analysis mode for each result.

## Video

The narrated video uses screenshots captured from the local app and n8n editor. The narration is synthesized. The walkthrough shows offline analysis and the verified local workflow.
