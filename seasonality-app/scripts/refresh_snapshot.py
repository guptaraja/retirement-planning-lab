"""Fetch Yahoo history and rebuild auditable, derived research outputs."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from seasonal.data import fetch_history
from seasonal.research import UNIVERSE, completed_returns, screen, halloween, walk_forward, performance
from seasonal.validation import compare_yahoo

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--as-of', default=datetime.now(timezone.utc).date().isoformat())
    args = parser.parse_args()
    target = ROOT/'research_snapshot'
    target.mkdir(exist_ok=True)
    panels = {'price': {}, 'adjusted': {}}
    provenance = []
    for ticker in UNIVERSE + ['BIL']:
        d = fetch_history(ticker)
        for basis in panels:
            panels[basis][ticker] = completed_returns(d.frame, basis, args.as_of)
        provenance.append(dict(ticker=ticker, fetched_at=d.fetched_at.isoformat(),
            daily_start=str(d.frame.index.min().date()), daily_end=str(d.frame.index.max().date()),
            daily_rows=len(d.frame), raw_frame_sha256=sha256(d.frame.to_csv().encode()).hexdigest(), warning=d.warning))
        print(ticker, len(d.frame), flush=True)
    for basis, series in panels.items():
        panel = pd.DataFrame(series).sort_index()
        panel.index.name = 'Month'
        panel.to_csv(target/f'monthly_{basis}.csv', float_format='%.12g')
    panel = pd.DataFrame(panels['adjusted']).sort_index()
    screen(panel[UNIVERSE]).to_csv(target/'screen.csv', index=False)
    halloween(panel[UNIVERSE]).to_csv(target/'halloween.csv', index=False)
    summaries = []
    for ticker in UNIVERSE:
        s = panel[ticker][panel.index.year >= 2006]
        for rule in ['learned', 'halloween']:
            for cost in [0, 10, 25]:
                bt = walk_forward(s, panel.BIL, cost_bps=cost, rule=rule)
                if bt.empty:
                    continue
                for strategy, col in [('Seasonal', 'Net'), ('Buy & hold', 'BuyHold')]:
                    summaries.append(dict(Ticker=ticker, Rule=rule, CostBps=cost, Strategy=strategy,
                        Start=str(bt.index.min()), End=str(bt.index.max()), **performance(bt[col], bt.Cash)))
                if cost == 10:
                    bt.to_csv(target/f'walk_forward_{ticker}_{rule}.csv')
    pd.DataFrame(summaries).to_csv(target/'backtests.csv', index=False)
    compare_yahoo().to_csv(target/'yahoo_validation.csv', index=False)
    manifest = dict(as_of=args.as_of, research_years=[2006, 2025], stability_split=2016,
        universe=UNIVERSE, cash_proxy='BIL', sources=provenance,
        created_at=datetime.now(timezone.utc).isoformat(),
        files={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(target.glob('*.csv'))})
    (target/'manifest.json').write_text(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
