# Investment analysis

**Recommendation: use the application for monitoring and portfolio risk discussion. The present evidence does not justify a standalone seasonal allocation rule.**

The primary sample is 2006–2025, uses Yahoo distribution-adjusted monthly returns and covers all 17 required securities. The application reproduces Yahoo’s price-return display and separately evaluates investment relevance. Current partial months never enter the research tests.

## Main findings

Seven of the 204 ticker/month contrasts have unadjusted p-values below 0.05. **None survives Holm correction.** This does not prove that seasonality is absent: multiple-testing control is conservative and twenty annual observations give limited power. It does mean the screen provides insufficient evidence to treat its strongest patterns as established investable effects.

| Historical pattern | Mean monthly return | Premium versus same-year other months | Raw p | Decision relevance |
|---|---:|---:|---:|---|
| AAPL in July | +7.28% | +5.30 pp | 0.0052 | Monitor and investigate earnings/product-cycle explanations |
| TLT in October | −1.58% | −2.08 pp | 0.0085 | Discuss duration exposure and event risk |
| XLE in August | −1.54% | −2.52 pp | 0.0223 | Research commodity and sector-regime dependence |
| QQQ in July | +3.52% | +2.37 pp | 0.0372 | Treat as overlapping equity evidence, not independent confirmation |

These premiums have the same sign in both ten-year halves, but all four have Holm-adjusted p=1 in the 204-test family. Hypothesized economic mechanisms are not causal findings of this study. AIQ and XLC each provide only seven complete years and receive no inferential signal.

## Implementability matters

The learned calendar rule trains only on prior years, switches between the security and BIL, and pays 10 bp for each full allocation change. The test spans January 2016 through October 2026, 130 months. These are retrospective simulations, not a prospective experiment.

| Security | Seasonal net CAGR | Buy-and-hold CAGR | Seasonal max drawdown | Buy-and-hold max drawdown |
|---|---:|---:|---:|---:|
| SPY | 6.72% | 14.66% | −16.86% | −23.93% |
| QQQ | 8.06% | 19.12% | −13.65% | −32.58% |
| TLT | 1.10% | −0.77% | −11.90% | −47.61% |

The SPY and QQQ timing rules substantially reduce compounded return. Reduced exposure also reduces observed drawdowns, so lower drawdown is not proof of alpha. TLT’s relative improvement occurred during a difficult bond period and its seasonal excess-return Sharpe is negative against BIL. Before considering a duration rule, compare with matched-exposure and factor-adjusted benchmarks. The fixed November–April rule also trails SPY and QQQ buy-and-hold in this sample. No winter–summer contrast survives its separate 17-test Holm correction.

## Replication result

Direct Yahoo website checks cover 240 cells across SPY, QQQ, TLT and AAPL. Full-precision Close matches 238 cells within display rounding. Rounding monthly price returns before aggregation explains both remaining median differences and matches all 240. Dividend-adjusted returns match 140. This supports split-adjusted Close for display replication and adjusted returns for investment analysis. Yahoo’s inclusive preset years and live MTD/YTD require explicit handling. See Methodology for the full comparison scope and tolerances.

## Institutional use and next decision

The implemented portfolio workspace translates security results into weighted monthly contributions and common-history risk diagnostics. It helps an investment team see whether a seasonal concern is material to its actual exposures. It exposes overlapping sector holdings and short common histories without silently changing weights.

1. **Monitor:** retain AAPL July, TLT October and XLE August as research questions, with event and macro context.
2. **Risk management:** use portfolio contributions to prioritize exposure reviews. Do not set limits from noisy seasonal means or a single worst historical month.
3. **Further research:** freeze hypotheses, add independent licensed data, test factor/duration-adjusted returns and exposure-matched benchmarks, then evaluate prospectively.
4. **Investment action:** no mechanical trade or allocation change based solely on these findings.

Principal limitations are the selected survivor universe, limited annual samples, shared factor exposures, revised price history, approximate distribution adjustment, unmodeled implementation constraints and repeated exploratory choices. Prior academic findings motivate the tests but do not establish this sample’s profitability. The accompanying sources distinguish prior research from this project’s calculations.
