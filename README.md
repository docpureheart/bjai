# Business Journal Acceptance Index (BJAI)

**Live Dashboard:** [https://docpureheart.github.io/bjai/](https://docpureheart.github.io/bjai/)

The **Business Journal Acceptance Index (BJAI)** is an open, interactive ranking and forecasting tool covering **1,290 global business school journals** across the symmetric union of the **ABDC Journal Quality List 2025 (A / A*)** and the **Chartered ABS Academic Journal Guide 2024 (2, 3, 4, and 4*)**.

Rather than relying on prestige tiers alone, BJAI helps researchers estimate where a manuscript has the strongest realistic chance of acceptance by combining prestige ratings with each journal's natural annual publishing capacity, sub-field share, and 15-year publication volume trends (2012 to 2026) to forecast 2027 output and expansion odds.

## Key Features
- **Match My Abstract:** Paste a manuscript title and abstract to identify top-fitting journals ranked by Accept-First, Balanced, or Fit-First priority, backed by live OpenAlex recent-paper evidence (2022+).
- **Interactive Filtering & Custom Weights:** Filter across 9 main fields, 29 sub-fields, ABDC 2025 grades, ABS 2024 ratings, tiers, and 4 standardized forecast trends (**Expanding**, **Stable**, **Mean-Reverting**, **Contracting**), or adjust scoring weights live.
- **Side-by-Side Comparison & Favorites:** Star journals privately in your browser and compare up to 6 titles on a shared 15-year trajectory chart and metric matrix.
- **Live OpenAlex Sync:** Refresh annual publication counts directly from OpenAlex and automatically roll forecasts forward as new annual data becomes available.

## Methodology & Data Sources
- **Journal Scope (1,290 Titles):** Symmetric union of [ABDC 2025 (A/A*)](https://abdc.edu.au/abdc-journal-quality-list/) and [Chartered ABS AJG 2024 (2+)](https://charteredabs.org/academic-journal-guide/academic-journal-guide-2024).
- **Bibliometrics & Homepages:** 15-year annual publication series (2012 to 2026) and verified journal homepages sourced from the [OpenAlex API](https://docs.openalex.org/api-entities/sources) and official publisher directories.
- **Forecasting Pipeline:**
  1. **Holt's Damped Trend Exponential Smoothing (`ETS(A,Ad,N)`):** Per-journal SSE-optimized forecast (`φ = 0.85`) generating 2027F paper volume and 95% prediction intervals.
  2. **Pooled L2 Logistic Regression:** Trained on 12,744 journal-year trajectories (2015 to 2025; out-of-sample 2026 ROC-AUC = 0.645) to estimate `P(Expand >= +2.5%)`.
- **Default Natural Scoring Weights:** **50% Capacity & Sub-Field Share** + **20% Prestige** + **30% Expansion** (smooth log-volume scaling with no artificial volume cutoff or tier cap).
