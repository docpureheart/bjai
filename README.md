# Business Journal Acceptance Index (BJAI)

Interactive 1,290-journal ranking and forecasting dashboard covering FT50, ABDC 2025 (A/A*), and Chartered ABS AJG 2024 (2+) business journals.

## Features
- **Match My Abstract**: Built-in manuscript matcher to rank best-fit journals.
- **FT50 & Active Special Issues Filters**: One-click filters for FT50 journals and verified open Special Issues.
- **Direct Special Issues Portals**: Every journal links directly to its publisher Call for Papers / Special Issues portal, with verified active calls shown in the Inspect drawer.
- **Weekly GitHub Actions Autopilot**: Automatically refreshes OpenAlex 15-year counts, rolls forecasts forward (`2027F` -> `2028F+`), prunes expired Special Issues, and scans FT50 & ABDC A* journals for new calls using `GEMINI_API_KEY`.

## Setup on GitHub Pages
1. Upload all files in this repository to GitHub.
2. Enable **Settings -> Pages -> Deploy from branch (`main`, `/root`)**.
3. (Optional for automatic Special Issue discovery) Add `GEMINI_API_KEY` under **Settings -> Secrets and variables -> Actions**.
