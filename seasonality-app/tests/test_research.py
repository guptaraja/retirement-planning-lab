from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from seasonal.research import completed_returns, holm, screen, portfolio_returns, performance, walk_forward
from seasonal.validation import compare_yahoo, read_panel


def test_holm_known_family_and_missing_hypothesis():
    assert holm([.01,.04,.03]).tolist()==pytest.approx([.03,.06,.06])
    assert holm([.01,np.nan])[0]==pytest.approx(.02)


def test_market_drift_is_not_a_seasonal_premium():
    idx=pd.period_range('2006-01','2025-12',freq='M')
    result=screen(pd.DataFrame({'A':.01}, index=idx))
    assert np.allclose(result.Premium,0)
    assert result.P.eq(1).all()


def test_incomplete_years_do_not_enter_paired_comparison():
    panel=read_panel()[['AIQ','XLC']]
    result=screen(panel)
    assert result.Years.eq(7).all()
    assert result.P.isna().all()
    assert result.Evidence.eq('Short history').all()


def test_stale_endpoint_cannot_create_next_month_return():
    daily=pd.DataFrame({'Close':[100,110,120,130]},index=pd.to_datetime(['2024-01-31','2024-02-14','2024-03-28','2024-04-30']))
    s=completed_returns(daily,'price','2024-05-01')
    assert pd.isna(s.loc['2024-02']) and pd.isna(s.loc['2024-03'])
    assert s.loc['2024-04']==pytest.approx(130/120-1)


def test_portfolio_uses_common_dates_and_no_weight_renormalization():
    p=pd.DataFrame({'A':[.1,np.nan,.2],'B':[-.1,.1,.1]},index=pd.period_range('2020-01',periods=3,freq='M'))
    result=portfolio_returns(p,{'A':.6,'B':.4})
    assert list(result)==pytest.approx([.02,.16])
    with pytest.raises(ValueError): portfolio_returns(p,{'A':.6,'B':.5})
    with pytest.raises(ValueError): portfolio_returns(p,{'A':1.2,'B':-.2})


def test_drawdown_includes_first_month_loss():
    result=performance(pd.Series([-.2,.1]))
    assert result['MaxDrawdown']==pytest.approx(-.2)


def test_walkforward_never_uses_current_or_future_year():
    p=read_panel(); s=p.SPY[p.index.year>=2006]
    baseline=walk_forward(s,p.BIL)
    changed=s.copy(); changed[changed.index.year>=2020]=.25
    other=walk_forward(changed,p.BIL)
    pd.testing.assert_series_equal(baseline.Weight[baseline.index.year<=2020],other.Weight[other.index.year<=2020])
    assert baseline.index.min()==pd.Period('2016-01')
    assert baseline.TrainingYears.iloc[0]==10
    assert walk_forward(p.AIQ,p.BIL).empty


def test_costs_reduce_wealth_and_dates_match_benchmark():
    p=read_panel(); s=p.SPY[p.index.year>=2006]
    zero=walk_forward(s,p.BIL,cost_bps=0)
    costly=walk_forward(s,p.BIL,cost_bps=25)
    assert (1+costly.Net).prod()<(1+zero.Net).prod()
    assert costly[['Net','BuyHold','Cash']].notna().all().all()
    assert np.allclose(costly.Net,(1-costly.Cost)*(1+costly.Gross)-1)


def test_external_yahoo_cells_with_fixed_display_tolerance():
    v=compare_yahoo()
    price=v[v.Basis.eq('price')]
    assert len(price)==240
    assert price[price.Metric.str.isdigit()].Pass.all()
    assert v[v.Basis.eq('price_rounded')].Pass.all()
    assert price.Pass.sum()==238


@pytest.mark.parametrize('page',['Universe research','Yahoo validation','Walk-forward test','Portfolio risk','Methodology & findings'])
def test_research_pages_render_without_network(page):
    app=AppTest.from_file(Path(__file__).resolve().parents[1]/'app.py',default_timeout=30)
    app.session_state['workspace']=page
    app.run()
    assert not app.exception


def test_short_history_backtest_explains_unavailability():
    app=AppTest.from_file(Path(__file__).resolve().parents[1]/'app.py',default_timeout=30)
    app.session_state['workspace']='Walk-forward test'
    app.run()
    next(x for x in app.selectbox if x.label=='Backtest security').set_value('AIQ').run()
    assert not app.exception
    assert 'Insufficient history' in app.warning[0].value
