# Local n8n Setup Guide (PulseCart)

1. **Start n8n locally** (using Node 26 + rebuilt `isolated-vm`) with your Gemini API key and env access enabled:
   ```bash
   export PATH="/opt/homebrew/bin:$PATH"
   export N8N_BLOCK_ENV_ACCESS_IN_NODE=false
   export GEMINI_API_KEY="your_actual_gemini_api_key"
   npx -y n8n@2.49.9
   ```
   Open `http://localhost:5678` in your browser.

2. **Import the Workflow**:
   - Click **`...` → Import from File...** and select `n8n/ecommerce_feedback_workflow.json`.

3. **Connect Google Forms (Sheets) & Gmail (Optional OAuth2 Setup)**:
   - In Google Cloud Console (`console.cloud.google.com`), enable **Google Sheets API** and **Gmail API**, create an **OAuth 2.0 Client ID (Web application)**, and add this Redirect URI:
     `http://localhost:5678/rest/oauth2-credential/callback`
   - In n8n, open **Google Form (Sheets Trigger)**, **Gmail Customer Email Trigger**, and **Send Gmail Escalation Alert** to attach your Google OAuth2 credential:
     - For **Google Form (Sheets Trigger)**: create a Google Form with questions `Feedback Text`, `Customer Category`, `Product or Service`, `Date`, `Rating`, link it to a Google Sheet, and paste that Sheet ID into `documentId`.
     - For **Send Gmail Escalation Alert**: replace `YOUR_EMAIL@gmail.com` with your email address.
   - *(Note: If you haven't connected Google OAuth yet, you can still test the **Feedback Webhook** immediately by temporarily disabling those 3 Google nodes.)*

4. **Publish & Test**:
   - Click **Publish** (top-right).
   - Open `http://localhost:8000` → **Analyze & n8n** → **Send via Local n8n**.
