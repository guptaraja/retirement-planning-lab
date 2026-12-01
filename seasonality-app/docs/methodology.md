# Methodology and validation

## Universe and price choice

The assignment universe is SPY, QQQ, TLT, AAPL, JPM, AIQ, FEZ, XLE, XLB, XLF, XLI, XLP, XLY, XLV, XLK, XLC and XLU. BIL is an additional cash-proxy ETF used only for implementation tests. All instruments trade in USD. FEZ retains economic foreign-currency exposure despite its USD quotation. The selected universe is a present-day survivor set, not a point-in-time security database.

Yahoo daily history is requested with `auto_adjust=False`. **Price returns** use split-adjusted Close without dividends and reproduce Yahoo’s seasonality display most closely. **Investment analysis** uses Adj Close, a distribution-adjusted return proxy. It is not an independently audited total-return index. Never apply split factors a second time. Yahoo adjustments and historical revisions can change results.

Monthly return = final valid trading close in month / final valid trading close in previous calendar month − 1. Compute returns before filtering years, retaining December as January’s baseline. Do not forward-fill an absent month or bridge it with a multi-month return. Reject nonpositive prices and duplicate dates deterministically. The research path masks a month whose final valid observation is more than seven calendar days before month-end, and masks the following return. This coarse stale-endpoint check is not a complete exchange-calendar audit. Internal daily gaps do not affect a valid endpoint return but remain a production data-quality limitation.

The first partial listing month lacks a prior month-end baseline and is excluded. Current-month MTD uses completed daily sessions and is excluded from research. Complete calendar years alone enter annual statistics and paired seasonality tests. Annual returns compound, rather than sum, monthly returns. Zero returns count in the win-rate denominator but not the positive count.

## Research design

The frozen baseline uses **2006–2025**, twenty complete calendar years, and a split at 2016. This is an analyst-selected, documented window, not a preregistered experiment. AIQ and XLC have only seven complete years. All 17 securities remain in the descriptive display. Ten complete years are required to calculate inferential p-values.

For each ticker/month, form one annual contrast: that month’s adjusted return minus the average of the other eleven returns in the same year. A two-sided one-sample t-test tests whether the contrast mean is zero. This controls for common annual drift and differs from testing whether an asset’s mean return is positive. Independent yearly contrasts and an adequately behaved sample mean are assumptions. Serial dependence, heteroskedastic regimes and fat tails may compromise small-sample inference. Pointwise 95% t intervals are not simultaneous confidence bands.

Apply Holm’s step-down correction to the fixed **17 × 12 = 204** family. Ineligible hypotheses count conservatively with p=1 internally and remain blank in reported p-values. Holm allows dependent hypotheses if their individual p-values are valid. It does not fix invalid individual tests, survivor bias, or research across alternative windows. Interactive window selection remains exploratory.

Persistence diagnostics compare 2006–2015 with 2016–2025, require five observations in each half to mark matching signs, and report leave-one-year-out premium bounds. A separate, explicitly labeled 17-test family compares the mean monthly November–April return with May–October using within-calendar-year contrasts. This is not a six-month compounded strategy return and does not independently confirm the main family.

## Yahoo website validation

On November 30, 2026, the rendered Yahoo seasonality pages were read directly for SPY, QQQ, TLT and AAPL. The stored observations include 2024 and 2025 monthly cells, AAPL’s 2020 split year, and selected 2016–2026 mean, median and win-rate summaries. This gives **240 separately observed website cells**: 108 historical monthly returns, 88 mean/median summaries and 44 win rates. These are display-validation targets, not statistically independent observations or an independent data vendor. November 2026 summaries and annual summaries are excluded because their live MTD/YTD inputs change. Stored evidence is in `validation/yahoo_observed.json`; cell-level comparisons are in `research_snapshot/yahoo_validation.csv`.

Tolerance follows Yahoo’s displayed precision: 0.005 percentage point (0.5 bp) for two-decimal returns and 0.5 percentage point for whole-percent win rates, with a negligible floating-point allowance. Full-precision Close matches **238/240** cells. Its two differences are December medians: SPY −0.629 bp and TLT −0.698 bp relative to Yahoo. Rounding individual monthly returns to two percentage decimals before aggregation matches **240/240**. Adjusted Close matches **140/240**. Early rounding is a plausible explanation for the median differences, not proof of Yahoo’s proprietary implementation. Investment calculations retain full precision.

Yahoo’s 10Y preset currently labels **2016–2026**, inclusive of eleven calendar years. The explorer now follows that endpoint convention. It deliberately defaults to excluding current MTD from summaries and excludes unfinished years from annual summaries. Yahoo’s website includes live MTD/YTD, so those totals can differ. Other potential differences include timestamps, revisions, distributions, missing endpoints, inception dates and rounding. No claim of exact agreement for every ticker, window or future Yahoo release is made.

## Investment implementation

The expanding-window simulation starts no earlier than January 2016 and requires ten prior complete years since 2006. At the beginning of each test year, the learned rule holds the security in months whose training mean exceeds the training overall monthly mean, otherwise BIL. Signals never use returns from the test year. The comparison rule holds the security November–April. Both are retrospective simulations with lagged inputs, not genuine prospective out-of-sample evidence.

The baseline cost is 10 bp per full portfolio allocation switch, with sensitivity at 0 and 25 bp. Cost is charged before monthly return and includes initial risk entry. A full round trip costs 20 bp at baseline. BIL fund expenses are embedded in prices. Buy-and-hold pays the same initial entry assumption and uses identical dates. Returns are gross of taxes, market impact beyond the assumed switch cost, and operational constraints. Execution assumes the prior month’s close. Training rules are available beforehand. Neither leverage nor shorting is used. All wealth charts start at one, and drawdown includes the first-month loss but excludes intramonth paths. Sharpe uses BIL excess returns and square-root-of-time annualization.

## Implemented institutional enhancement

The portfolio workspace accepts user-defined long-only weights totaling 100%, aligns observations across all positive-weight holdings without renormalizing missing constituents, and shows monthly return contributions, uncertainty and worst observed calendar-month outcomes. Fixed weights imply monthly rebalancing, with results shown gross of portfolio rebalance costs. This connects a seasonal observation to actual exposure and makes shortened common histories visible. A default 60% SPY/40% TLT portfolio is illustrative, not a recommendation. Portfolio inference corrects its own 12-month family and remains exploratory after weight selection.

Further institutional extensions: licensed point-in-time data and benchmarks, exchange-calendar reconciliation, factor/duration attribution, block-bootstrap and data-snooping corrections, mandate and liquidity limits, execution models, and a frozen prospective paper-trading log.

## Reproducibility and AI use

The repository contains deterministic analytics, tests, derived monthly snapshots, source timestamps and daily-frame hashes. Raw daily cache files and secrets are excluded from Git. The live explorer refreshes separately from the frozen submission snapshot. Reproduce from the snapshot offline or explicitly refresh Yahoo data using the documented scripts. Updated data may revise findings. AI assisted implementation and drafting; the candidate must review, understand and defend the code, data choices and conclusions. No independent human approval is implied.
