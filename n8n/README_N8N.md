# Local n8n setup

1. Start the app with `python3 app/server.py` from Project_Source. Configure `.env` for live Gemini analysis or omit the key for offline rules.
2. Start n8n locally (for example, `npx n8n`) and import `n8n/ecommerce_feedback_workflow.json` using the workflow menu.
3. Publish/activate the workflow. The production webhook is `http://localhost:5678/webhook/ecommerce-feedback`.
4. In the app, open Analyze Feedback and select **Send via Local n8n**. The workflow validates the fields, calls the app's analysis endpoint, and the app saves the result and refreshes the dashboard.

This workflow assumes n8n and the app run on the same host. If n8n runs in Docker, change the HTTP Request node URL to an address that reaches the host app, such as `http://host.docker.internal:8000/api/analyze` on Docker Desktop. The app stores the Gemini key on the server; n8n does not need it. Google Forms and Gmail credentials are not required for this webhook demonstration.
