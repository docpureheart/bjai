# Business Journal Acceptance Index (BJAI)

Global Business School Priority List (1,290 Journals; ABDC 2025 A/A* union Chartered ABS AJG 2024 2+).

## 1. Deploy the Website on GitHub Pages
1. Upload `index.html` and `README.md` to the root of `docpureheart/bjai` (`main` branch).
2. Open **Settings > Pages**, set **Source** to **Deploy from a branch** (`main` / `/ (root)`), and click **Save**.
3. Your site will go live at `https://docpureheart.github.io/bjai/`.

## 2. Optional: Enable Silent Background Gemini AI Matching (Free Cloudflare Worker)
1. Sign in at [dash.cloudflare.com](https://dash.cloudflare.com) and go to **Workers & Pages > Create Worker**.
2. Paste the contents of `cloudflare_worker.js` and click **Deploy**.
3. In the Worker's **Settings > Variables and Secrets**, add a secret named `GEMINI_API_KEY` with your Google AI Studio API key.
4. Copy your Worker URL (for example, `https://bjai-ai.yourname.workers.dev`) and paste it into `const AI_WORKER_URL = "";` inside `index.html`, then commit `index.html` on GitHub.
