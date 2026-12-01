"""Compare calculated values with independently observed Yahoo website cells."""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def read_panel(basis='adjusted'):
    frame = pd.read_csv(ROOT/'research_snapshot'/f'monthly_{basis}.csv', index_col=0)
    frame.index = pd.PeriodIndex(frame.index, freq='M')
    return frame


def compare_yahoo():
    evidence = json.loads((ROOT/'validation/yahoo_observed.json').read_text())
    rows = []
    for basis in ['price', 'price_rounded', 'adjusted']:
        panel = read_panel('price' if basis == 'price_rounded' else basis)
        if basis == 'price_rounded':
            panel = (panel*100).round(2)/100
        for ticker, observed in evidence['tickers'].items():
            s = panel[ticker]
            selected = s[(s.index.year >= 2016) & (s.index.year <= 2026)]
            for label, values in observed.items():
                if label == 'url':
                    continue
                for month, expected in enumerate(values, 1):
                    if label.isdigit():
                        actual = s.get(pd.Period(f'{label}-{month:02d}', freq='M'), float('nan')) * 100
                    else:
                        if month == 11:
                            continue  # moving intraday MTD; no claim to validate it
                        x = selected[selected.index.month == month].dropna()
                        actual = (x.mean() if label == 'Average' else x.median() if label == 'Median' else (x > 0).mean()) * 100
                    tolerance = .500001 if label == 'Win Rate' else .005001
                    rows.append(dict(Ticker=ticker, Basis=basis, Metric=label, Month=month,
                        YahooPercent=expected, ReplicaPercent=actual,
                        DifferenceBps=(actual-expected)*100, ToleranceBps=tolerance*100,
                        Pass=abs(actual-expected) <= tolerance))
    return pd.DataFrame(rows)
