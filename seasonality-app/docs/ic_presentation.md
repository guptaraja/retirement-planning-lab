# Investment Committee presentation

Eight editable slides: https://chatgpt.com/space/page_86329a75004c8191a4f581841a2b7706

The following outline preserves the presentation’s structure and numerical sources within the repository. The presentation owner can export it as PowerPoint and share the deck separately.

1. **Seasonality for monitoring and portfolio risk review.** Recommendation: insufficient evidence for a standalone calendar allocation rule.
2. **Methodology and universe.** All 17 assignment securities. Close for Yahoo replication, Adj Close for research. 2006–2025. Same-year paired month premium, 204-test Holm correction, lagged implementation. AIQ/XLC seven years.
3. **Yahoo validation.** Full-precision Close 238/240, monthly-rounded Close 240/240, adjusted Close 140/240. Two median differences below 0.7 bp. Source: `yahoo_validation.csv` and captured website evidence.
4. **No monthly effect survives the full family.** Seven nominal p-values below 0.05, zero after correction. Source: `screen.csv`. Limited power does not prove absence.
5. **Persistent signs remain research questions.** Early/recent premiums: AAPL July +5.27/+5.33 pp, TLT October −1.40/−2.75 pp, XLE August −2.52/−2.52 pp. Holm p=1 for all. Source: `screen.csv`.
6. **Calendar timing sacrifices equity returns.** January 2016–October 2026, 10 bp switching cost: SPY seasonal/buy-hold CAGR 6.72%/14.66%, QQQ 8.06%/19.12%, TLT 1.10%/−0.77%. Lower exposure explains part of improved drawdowns. Source: `backtests.csv`.
7. **Portfolio attribution makes the evidence usable.** Editable weights, common observations, monthly return contributions and short-history warnings. Illustrative 60% SPY/40% TLT. Source: adjusted monthly snapshot, multiplied by weights before grouping by calendar month.
8. **Investment decision and next steps.** Monitoring and exposure review now. Licensed point-in-time data, factor/duration controls, realistic execution and frozen prospective evaluation before allocating capital.

Speaker notes contain methods, caveats, references and links. Academic work informs the research design and is distinct from this project's empirical findings. See `research_sources.md` for full citations and `methodology.md` for reproducibility and AI-use disclosure.
