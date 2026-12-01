"""Reproducible seasonality inference and investment diagnostics (decimal returns)."""
import numpy as np
import pandas as pd
from scipy import stats

from .analytics import monthly_returns

UNIVERSE = ['SPY', 'QQQ', 'TLT', 'AAPL', 'JPM', 'AIQ', 'FEZ', 'XLE', 'XLB',
            'XLF', 'XLI', 'XLP', 'XLY', 'XLV', 'XLK', 'XLC', 'XLU']


def completed_returns(daily, basis='adjusted', as_of=None):
    """Reject future/partial months and stale endpoints; do not bridge missing months."""
    now = pd.Timestamp(as_of) if as_of is not None else pd.Timestamp.now(tz='America/New_York')
    current = pd.Period(year=now.year, month=now.month, freq='M')
    result = monthly_returns(daily, basis)
    field = 'Close' if basis == 'price' else 'Adj Close'
    dates = pd.DatetimeIndex(daily.index).tz_localize(None)
    valid = pd.to_numeric(daily[field], errors='coerce').to_numpy() > 0
    endpoints = pd.Series(dates[valid], index=dates[valid].to_period('M')).groupby(level=0).max()
    for period, endpoint in endpoints.items():
        if (period.end_time.normalize() - endpoint.normalize()).days > 7:
            result.loc[period] = np.nan
            if period + 1 in result.index:
                result.loc[period + 1] = np.nan
    return result[result.index < current]


def year_matrix(series):
    s = series.dropna()
    frame = pd.DataFrame({'year': s.index.year, 'month': s.index.month, 'return': s.values})
    if frame.empty:
        return pd.DataFrame(columns=range(1, 13), dtype=float)
    return frame.pivot(index='year', columns='month', values='return').reindex(columns=range(1, 13)).dropna()


def holm(pvalues):
    """Holm familywise correction, valid under arbitrary dependence. Missing tests count."""
    p = np.asarray(pvalues, dtype=float)
    safe = np.where(np.isfinite(p), p, 1.)
    order = np.argsort(safe)
    corrected = np.minimum(1., np.maximum.accumulate(safe[order] * np.arange(len(p), 0, -1)))
    result = np.empty(len(p))
    result[order] = corrected
    result[~np.isfinite(p)] = np.nan
    return result


def _mean_ci(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 2:
        return np.nan, np.nan
    half = stats.t.ppf(.975, len(x)-1) * stats.sem(x)
    return x.mean()-half, x.mean()+half


def screen(panel, start=2006, end=2025, split=2016):
    """Month premium = month return minus same year's other 11-month mean.

    Complete calendar years only. t inference assumes independent yearly contrasts.
    Fixed family: every supplied ticker x 12, including ineligible hypotheses.
    """
    rows = []
    for ticker in panel:
        s = panel[ticker][(panel.index.year >= start) & (panel.index.year <= end)]
        matrix = year_matrix(s)
        for month in range(1, 13):
            x = matrix[month]
            contrast = x - matrix.drop(columns=month).mean(axis=1)
            n = len(x)
            early, late = contrast[contrast.index < split], contrast[contrast.index >= split]
            mean_lo, mean_hi = _mean_ci(x)
            low, high = _mean_ci(contrast)
            p = float(stats.ttest_1samp(contrast, 0).pvalue) if n >= 10 and contrast.std() > 1e-12 else (1. if n >= 10 and abs(contrast.mean()) < 1e-12 else np.nan)
            loo = (contrast.sum()-contrast)/(n-1) if n > 1 else pd.Series(dtype=float)
            rows.append(dict(Ticker=ticker, Month=month, Years=n, Mean=x.mean(), Median=x.median(),
                WinRate=(x > 0).mean() if n else np.nan, MeanLow=mean_lo, MeanHigh=mean_hi,
                Premium=contrast.mean(), PremiumLow=low, PremiumHigh=high, P=p,
                Early=early.mean(), Recent=late.mean(), EarlyN=len(early), RecentN=len(late),
                SameSign=bool(len(early) >= 5 and len(late) >= 5 and early.mean()*late.mean() > 0),
                LooLow=loo.min(), LooHigh=loo.max(), Worst=x.min(), Best=x.max()))
    result = pd.DataFrame(rows)
    result['HolmP'] = holm(result.P)
    result['Evidence'] = np.select([result.Years < 10, (result.HolmP < .05) & result.SameSign,
                                    result.HolmP < .05],
        ['Short history', 'Research candidate', 'Unstable across subperiods'], default='Descriptive only')
    return result


def halloween(panel, start=2006, end=2025):
    rows = []
    for ticker in panel:
        s = panel[ticker][(panel.index.year >= start) & (panel.index.year <= end)]
        m = year_matrix(s)
        d = m[[1, 2, 3, 4, 11, 12]].mean(axis=1) - m[[5, 6, 7, 8, 9, 10]].mean(axis=1)
        p = float(stats.ttest_1samp(d, 0).pvalue) if len(d) >= 10 and d.std() > 1e-12 else np.nan
        rows.append({'Ticker': ticker, 'Years': len(d), 'WinterMinusSummer': d.mean(), 'P': p})
    out = pd.DataFrame(rows)
    out['HolmP'] = holm(out.P)
    return out


def portfolio_returns(panel, weights):
    w = pd.Series(weights, dtype=float)
    if w.empty or not np.isfinite(w).all() or (w < 0).any() or abs(w.sum()-1) > 1e-8:
        raise ValueError('Long-only weights must be finite, nonnegative and sum to 100%.')
    w = w[w > 0]
    if not w.index.isin(panel.columns).all():
        raise ValueError('Every weighted ticker needs return data.')
    aligned = panel[w.index].dropna()
    if aligned.empty:
        raise ValueError('No common observations exist for these holdings.')
    # Fixed weights imply monthly rebalancing. No silent renormalization on missing data.
    return aligned.mul(w).sum(axis=1).rename('Portfolio')


def performance(series, cash=None):
    s = series.dropna()
    if s.empty:
        return {}
    # Insert initial wealth so a loss in the first month counts in drawdown.
    wealth = np.r_[1., np.cumprod(1+s.to_numpy())]
    excess = s if cash is None else s - cash.reindex(s.index)
    vol = s.std(ddof=1)*np.sqrt(12)
    return {'Months': len(s), 'CAGR': wealth[-1]**(12/len(s))-1,
            'Volatility': vol, 'MaxDrawdown': (wealth/np.maximum.accumulate(wealth)-1).min(),
            'Sharpe': excess.mean()/excess.std(ddof=1)*np.sqrt(12) if excess.std(ddof=1)>1e-12 else np.nan}


def walk_forward(series, cash, start=2016, min_years=10, cost_bps=10., rule='learned'):
    """Train on completed years strictly before test year. Allocation known a year ahead.

    Cash uses BIL adjusted returns. 10 bps per full portfolio allocation switch,
    charged on initial risk entry and exit as well. No leverage or shorting.
    """
    full = year_matrix(series)
    rows = []
    previous_weight = 0.
    previous_period = None
    for period, r in series.dropna().items():
        if period.year < start or period not in cash.index or pd.isna(cash.loc[period]):
            continue
        training = full[full.index < period.year]
        if len(training) < min_years:
            continue
        if previous_period is not None and period != previous_period + 1:
            raise ValueError('Backtest has missing months; choose a contiguous sample.')
        weight = float(period.month in [11, 12, 1, 2, 3, 4]) if rule == 'halloween' else float(training[period.month].mean() > training.to_numpy().mean())
        turnover = abs(weight-previous_weight)
        gross = weight*r + (1-weight)*cash.loc[period]
        cost = turnover*cost_bps/10000
        rows.append({'Period': period, 'Weight': weight, 'TrainingYears': len(training),
                     'Asset': r, 'Cash': cash.loc[period], 'Gross': gross, 'Cost': cost,
                     'Net': (1-cost)*(1+gross)-1, 'Turnover': turnover})
        previous_weight, previous_period = weight, period
    if not rows:
        return pd.DataFrame()
    result = pd.DataFrame(rows).set_index('Period')
    result['BuyHold'] = result.Asset
    result.iloc[0, result.columns.get_loc('BuyHold')] = (1-cost_bps/10000)*(1+result.Asset.iloc[0])-1
    return result
