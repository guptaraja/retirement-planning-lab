"""Verify the frozen research outputs offline, including provenance hashes."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from seasonal.research import UNIVERSE, screen, halloween, walk_forward, performance
from seasonal.validation import read_panel, compare_yahoo


def main():
    target=ROOT/'research_snapshot'
    manifest=json.loads((target/'manifest.json').read_text())
    for name,digest in manifest['files'].items():
        if sha256((target/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(f'Snapshot integrity mismatch: {name}')
    panel=read_panel()
    checks=[(screen(panel[UNIVERSE]),'screen.csv'),(halloween(panel[UNIVERSE]),'halloween.csv'),
            (compare_yahoo(),'yahoo_validation.csv')]
    for actual,name in checks:
        expected=pd.read_csv(target/name)
        pd.testing.assert_frame_equal(actual,expected,check_dtype=False,atol=1e-10,rtol=1e-9)
    count=0
    saved=pd.read_csv(target/'backtests.csv')
    for row in saved.itertuples():
        bt=walk_forward(panel[row.Ticker][panel.index.year>=2006],panel.BIL,cost_bps=row.CostBps,rule=row.Rule)
        values=performance(bt.Net if row.Strategy=='Seasonal' else bt.BuyHold,bt.Cash)
        for name,value in values.items():
            if not np.isclose(value,getattr(row,name),atol=1e-10,rtol=1e-9,equal_nan=True):
                raise ValueError(f'Backtest mismatch: {row.Ticker} {name}')
        count+=1
    print(f'Verified {len(manifest["files"])} file hashes, 204 monthly hypotheses, Yahoo comparisons and {count} backtest summary rows.')


if __name__=='__main__':
    main()
