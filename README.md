# PulseCart AI — Case Study 41: E-Commerce Customer Feedback & Sentiment Analysis

## Quick Start

1. **Configure Gemini API Key**
   ```bash
   cp .env.example .env
   # Edit .env and set GEMINI_API_KEY=your_actual_key
   ```

2. **Start the Automated Dashboard**
   ```bash
   python3 app/server.py
   ```
   Open **http://localhost:8000** in your browser.

3. **Run Local n8n (Optional for Automation Demo)**
   ```bash
   export GEMINI_API_KEY="your_actual_key"
   npx n8n
   ```
   Open **http://localhost:5678**, import `n8n/ecommerce_feedback_workflow.json`, and toggle it **Active**.

4. **Run the 5 Test Cases via CLI**
   ```bash
   python3 tests/validate_5_cases.py
   ```
