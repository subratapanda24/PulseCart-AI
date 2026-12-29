# PulseCart AI — Case Study 41

Customer feedback and sentiment analysis prototype for AI and Prompt Engineering, ITM Skills University.

The app accepts feedback, runs a three stage Gemini prompt pipeline, saves analysis and refreshes a dashboard. It also supports a clearly labeled offline classifier when the API is unavailable.

## Live deployment

- **Live app:** add your Render URL here after deploying.
- **GitHub:** this repository.

### Deploy from GitHub with Render

1. Push this repository to GitHub. Keep `.env` and API keys out of Git.
2. In Render, select **New → Blueprint**, connect GitHub and select this repository. Render reads `render.yaml` from the repository root.
3. Enter your Gemini API key for `GEMINI_API_KEY` in Render. Set `GEMINI_MODEL` to a model available to your account if needed.
4. Apply the blueprint and wait for the service to finish deploying. Open the `onrender.com` URL shown on the service page.
5. Submit a synthetic comment. Check the result's **Mode** field: `gemini_live` means the model responded; `demo_fallback` means offline rules were used. Copy the public URL into this README and your submission.

Alternatively, create a Render **Web Service** from the repo with runtime Python, build command `python3 -m compileall -q app prompts`, start command `python3 app/server.py`, and the environment variables shown in `render.yaml`.

Render's free web service can sleep after inactivity. Its filesystem is temporary, so new feedback can disappear on restart or redeploy. For persistent storage, use a paid service with a disk and set `DATA_DIR` to a directory on that disk. The public demo is shared: enter synthetic data only. Public analysis is limited to 30 submissions per hour per running instance to limit API usage.

The public app runs the analysis pipeline directly. The n8n export is included for local demonstration; its localhost webhook is not publicly reachable. See [n8n setup](n8n/README_N8N.md). If a separate hosted n8n service is required, change its HTTP Request node to the deployed app's `/api/analyze` URL and configure access in that service.

## Run locally

Requires Python 3; the app has no third party Python dependencies.

```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY if you want live Gemini analysis.
python3 app/server.py
```

Open `http://localhost:8000`. Without a key, the app uses offline rules. For local n8n, follow [the setup guide](n8n/README_N8N.md).

## Submission files

| Item | Location |
|---|---|
| Application | `app/` |
| Three prompts and comparisons | `prompts/` |
| Sample feedback and sentiment report | `datasets/`, `data/`, `docs/Sentiment_Report.md` |
| Five cases and recorded results | `datasets/test_cases_5.json`, `data/verification_results.csv` |
| Workflow diagram and n8n export | `docs/Workflow_Diagram.png`, `n8n/` |
| Final report and demo video | `submission/Final_Report.pdf`, `submission/Demo_Video.mp4` |

The included report and video document the local prototype and offline results. The local n8n webhook was verified with offline analysis. Live Gemini connectivity was not verified in the preparation environment. See [verification notes](docs/Verification_Notes.md).

## ZIP submission

The GitHub repository is the source of truth. A ZIP can be generated from the repository using GitHub **Code → Download ZIP**, or attached separately to the course portal. Do not commit a second ZIP containing the same files.
