# System Architecture & n8n Workflow Diagram

```mermaid
flowchart LR
    A["Online Form / Email / Review"] --> B["n8n Webhook Trigger\n(/webhook/ecommerce-feedback)"]
    B --> C["Validate 5 Fields\n(Text, Category, Product, Date, Rating)"]
    C --> D["Prompt 1: Gemini 2.5 Flash\nSentiment & Mismatch Detection"]
    D --> E["Prompt 2: Gemini 2.5 Flash\nComplaint Category & Tags"]
    E --> F["Prompt 3: Gemini 2.5 Flash\nActionable Recommendations"]
    F --> G["Merge Structured JSON"]
    G --> H["POST /api/webhook/n8n\nPulseCart Automated Dashboard"]
    H --> I["Live KPIs, Waveform, Queue & PDF Report"]
```
