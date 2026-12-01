# Data IHSG integrations

## IDX daily statistics

GitHub Actions updates at 00.17 and 08.17 WIB. It reads official IDX daily
statistics PDFs and publishes validated prices, net foreign flow, and
participation when the layout is supported. The chart itself uses the
TradingView widget for `IDX:COMPOSITE`. See the [source and deployment
instructions](./README.md) for supported IDX/KSEI reports and run diagnostics.

## Gemini

1. Open [Google AI Studio API Keys](https://aistudio.google.com/apikey),
   revoke the old key if it was shared, and create a replacement.
2. In [Cloudflare Workers & Pages](https://dash.cloudflare.com/), choose
   **Create application**, create a Worker, and deploy it.
3. Open the Worker editor, replace the example code with
   [gemini-worker.js](./gemini-worker.js), then deploy the new version.
4. In the Worker's **Settings → Variables and Secrets**, add these entries.

   | Name | Type | Value |
   | --- | --- | --- |
   | `DASHBOARD_ORIGIN` | Text | `https://amedenthusiast.github.io` |
   | `GEMINI_MODEL` | Text | `gemini-3.1-flash-lite`, if enabled in your project |
   | `GEMINI_API_KEY` | Secret | Your replacement AI Studio key |
   | `ASSESSMENT_TOKEN` | Secret | A separate long random access token |

5. Copy your Worker's HTTPS URL. In GitHub, go to **Settings → Secrets and
   variables → Actions → Variables → New repository variable**. Set
   `ASSESSMENT_ENDPOINT` to the Worker URL. Run **Data IHSG Pages** from
   the GitHub Actions page and wait for deployment to succeed.
6. Open Screener or Stock Detail, click **AI Assessment**, and enter the
   `ASSESSMENT_TOKEN` from step 4. The dashboard sends the displayed
   assessment context to your Worker, which calls Gemini. The token is
   held in browser memory for this tab. Keep the Gemini API key in Cloudflare.

