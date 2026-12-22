# Business Journal Acceptance Index (BJAI)

**Live Dashboard:** [docpureheart.github.io/bjai](https://docpureheart.github.io/bjai/)

The **Business Journal Acceptance Index (BJAI)** is an open, interactive ranking and forecasting dashboard covering **1,290 global business school journals** across the **Financial Times 50 (FT50)**, **ABDC Journal Quality List 2025 (A / A\*)**, and **Chartered ABS Academic Journal Guide 2024 (2+)**.

It is designed to help researchers move beyond prestige alone—showing where a manuscript has the strongest realistic path to publication based on **publishing capacity**, **sub-field share**, **multi-year growth momentum**, and **live Calls for Papers**.

---

## What Makes BJAI Different

- **Acceptance-Oriented Ranking:** Combines journal prestige with annual publishing capacity and sub-field share so high-volume, growing outlets surface alongside flagship journals.
- **15-Year Trends & Next-Year Forecasts:** Tracks 15 years of OpenAlex publication volume (2012–2026) and applies damped-trend time-series forecasting with outlier dampening to estimate next-year output and expansion probability.
- **Plain-English Trend Signals:** Instantly separates **Expanding**, **Stable**, **Mean-Reverting**, and **Contracting** journals—keeping technical model details tucked inside each journal's **Inspect** panel for readers who want them.
- **Match My Abstract:** Paste a title or abstract directly on the site to surface best-fit journals by field, scope, and current momentum.
- **One-Click FT50 & Special Issues Filters:** Filter down to **FT50** journals or titles with verified **Active Special Issues**, with direct Call for Papers portal links for every journal in the index.
- **Automated Weekly Updates:** Forecasts, expired Special Issue pruning, and new FT50 / ABDC A\* Call for Papers checks refresh automatically in the background so the dashboard stays current year after year.

---

## How to Use the Dashboard

1. **Filter by your target tier:** Narrow by Main Field, Sub-Field, ABDC 2025, ABS 2024, **FT50 Only**, or **Active SI**—or click any of the four trend status cards at the top.
2. **Inspect any journal:** Click a journal title or **Inspect** to view its 15-year publication chart, next-year forecast interval, component score breakdown, OpenAlex topics, and verified open Special Issues with deadlines.
3. **Compare & export:** Star favorites, compare journals side by side, adjust the pillar weights (`Capacity / Prestige / Expansion`) to match your priorities, or export your filtered shortlist to **CSV**.

---

## Data & Methodology

- **Journal Universe:** Symmetric union of ABDC 2025 (A / A\*) and Chartered ABS AJG 2024 (2+), with **48 FT50** titles tagged inside the index.
- **Publication Data:** Annual works counts sourced from [OpenAlex](https://openalex.org/).
- **Forecasting:** Damped-trend exponential smoothing (`ETS(A,Ad,N)`) paired with L2-regularized logistic regression expansion probabilities.
- **Special Issues:** All 1,290 journals link directly to their official publisher Special Issues / Call for Papers portals, alongside a continuously pruned set of verified active calls for FT50 and top ABDC A\* journals.

---

*Built to make academic journal selection more transparent, data-driven, and practical for business and management researchers worldwide.*
