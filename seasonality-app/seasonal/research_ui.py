"""Institutional research workspaces backed by a versioned Yahoo data snapshot."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from .analytics import MONTHS
from .research import UNIVERSE, screen, portfolio_returns, performance, walk_forward
from .validation import read_panel, compare_yahoo

ROOT = Path(__file__).resolve().parents[1]


def csv_download(frame, label, filename):
    out = frame.copy()
    if isinstance(out.index, pd.PeriodIndex):
        out.index = out.index.astype(str)
    st.download_button(label, out.to_csv(index=True), filename, 'text/csv')


def formatted(frame):
    styles = {c:'{:.2%}' for c in ['Mean','Median','WinRate','Premium','PremiumLow','PremiumHigh',
        'MeanLow','MeanHigh','Early','Recent','LooLow','LooHigh','Worst','Best','CAGR','Volatility','MaxDrawdown'] if c in frame}
    styles.update({c:'{:.4f}' for c in ['P','HolmP','Sharpe'] if c in frame})
    return frame.style.format(styles, na_rep='—')


def render(page):
    manifest = json.loads((ROOT/'research_snapshot/manifest.json').read_text())
    st.caption(f"Reproducible research snapshot · as of {manifest['as_of']} · completed months through October 2026. Explorer prices refresh separately.")
    if page == 'Yahoo validation':
        return validation_page()
    if page == 'Methodology & findings':
        for name in ['analysis.md', 'methodology.md', 'research_sources.md']:
            with st.expander(name.replace('_',' ').replace('.md','').title(), expanded=name=='analysis.md'):
                st.markdown((ROOT/'docs'/name).read_text())
        st.link_button('Source code and reproducibility instructions', 'https://github.com/guptaraja/retirement-planning-lab/tree/seasonal-streamlit-20261124/seasonality-app')
        csv_download(read_panel(), 'Download derived monthly snapshot', 'seasonal-research-snapshot.csv')
        return
    if page == 'Walk-forward test':
        return backtest_page(read_panel())
    if page == 'Portfolio risk':
        return portfolio_page(read_panel())
    st.subheader('Universe evidence screen')
    a, b, c = st.columns(3)
    basis = a.selectbox('Research return basis', ['Dividend-adjusted', 'Price return'])
    years = b.slider('Complete research years', 2006, 2025, (2006, 2025))
    ticker = c.selectbox('Inspect security', UNIVERSE)
    panel = read_panel('adjusted' if basis == 'Dividend-adjusted' else 'price')
    s = screen(panel[UNIVERSE], *years)
    m = st.columns(3)
    m[0].metric('Ticker/month hypotheses', len(s))
    m[1].metric('Unadjusted p < 0.05', int(s.P.lt(.05).sum()))
    m[2].metric('After Holm correction', int(s.HolmP.lt(.05).sum()))
    st.info('The test asks whether a calendar month differs from the same year’s other months. A positive average alone can reflect the market risk premium. All 204 hypotheses remain in the correction family; at least 10 complete years are required for inference.')
    metric = st.selectbox('Heatmap statistic', ['Mean', 'Premium', 'WinRate'])
    matrix = s.pivot(index='Ticker', columns='Month', values=metric).reindex(UNIVERSE)
    matrix.columns = MONTHS
    fig = px.imshow(matrix*100, aspect='auto', color_continuous_scale='RdBu', color_continuous_midpoint=50 if metric=='WinRate' else 0, labels={'color':'Percent'}, text_auto='.1f')
    fig.update_layout(height=650, margin=dict(t=20,b=20,l=0,r=0))
    st.plotly_chart(fig, width='stretch')
    detail = s[s.Ticker.eq(ticker)].copy()
    st.subheader(f'{ticker}: seasonal premium and uncertainty')
    fig = go.Figure(go.Bar(x=MONTHS, y=detail.Premium*100,
        error_y=dict(type='data', array=(detail.PremiumHigh-detail.Premium)*100,
                     arrayminus=(detail.Premium-detail.PremiumLow)*100), marker_color='#3957d5'))
    fig.update_layout(yaxis_title='Month minus other months (percentage points)', height=350)
    st.plotly_chart(fig, width='stretch')
    st.caption('Pointwise 95% t intervals, not simultaneous bands. Inference assumes independent yearly contrasts. Holm-adjusted p-values control the 204-test family. Changing windows repeatedly creates additional selection bias beyond this correction.')
    cols=['Month','Years','Mean','Median','WinRate','Premium','P','HolmP','Early','Recent','SameSign','LooLow','LooHigh','Evidence']
    st.dataframe(formatted(detail[cols].assign(Month=MONTHS)), hide_index=True, width='stretch')
    st.caption('Early = 2006–2015 and Recent = 2016–2025, intersected with your selection. SameSign requires five years in both. LooLow/High remove each year in turn. AIQ and XLC have seven complete years in the baseline sample.')
    csv_download(s, 'Download all 204 evidence rows', 'seasonality-evidence.csv')


def backtest_page(panel):
    st.subheader('Walk-forward investment test')
    a,b,c=st.columns(3)
    ticker=a.selectbox('Backtest security', UNIVERSE)
    rule_label=b.selectbox('Rule', ['Above-average calendar months', 'November–April'])
    cost=c.slider('Cost per full allocation switch (bps)', 0, 50, 10, 5)
    rule='learned' if rule_label.startswith('Above') else 'halloween'
    series=panel[ticker][panel.index.year>=2006]
    bt=walk_forward(series, panel.BIL, cost_bps=cost, rule=rule)
    st.markdown('Each January, the learned rule uses only earlier complete years to select months whose historical mean exceeds the training sample’s overall monthly mean. It holds the selected security in those months and BIL otherwise. The comparison rule uses the published November–April calendar. Both require ten prior years, start no earlier than 2016, and use identical test dates for buy-and-hold.')
    if bt.empty:
        st.warning('Insufficient history for a ten-year training period. No backtest is fabricated for this security.')
        return
    st.caption(f'Test period: {bt.index.min()}–{bt.index.max()} · Cash proxy: BIL adjusted returns · Latest month excluded · No leverage')
    wealth=(1+bt[['Net','BuyHold','Cash']]).cumprod()
    wealth.index=wealth.index.to_timestamp()
    baseline=pd.DataFrame([[1.,1.,1.]],columns=wealth.columns,index=[(bt.index.min()-1).to_timestamp()])
    wealth=pd.concat([baseline,wealth]).rename(columns={'Net':'Seasonal, net','BuyHold':'Buy & hold','Cash':'BIL cash proxy'})
    st.plotly_chart(px.line(wealth, labels={'value':'Growth of $1','index':'Date','variable':'Strategy'}), width='stretch')
    metrics=pd.DataFrame({name:performance(bt[col],bt.Cash) for name,col in [('Seasonal','Net'),('Buy & hold','BuyHold'),('BIL','Cash')]}).T
    st.dataframe(formatted(metrics), width='stretch')
    st.caption(f"Average risk-asset exposure: {bt.Weight.mean():.0%}. Switch turnover: {bt.Turnover.sum():.0f} × portfolio value. Costs apply before monthly returns and to initial risk entry. Monthly drawdowns omit intramonth losses. Sharpe uses BIL as the excess-return benchmark.")
    st.warning('This is a historical simulation with lagged signals, not a prospective holdout. Lower exposure can improve drawdown without creating alpha. Revised Yahoo data, taxes, market impact, implementation shortfall, and mandate constraints limit the inference.')
    csv_download(bt, 'Download signals, costs and returns', f'{ticker}-walk-forward.csv')


def portfolio_page(panel):
    st.subheader('Portfolio calendar risk and attribution')
    st.markdown('Translate security patterns into a mandate’s exposures. Enter long-only weights adding to 100%. Returns use common observations and fixed weights rebalanced monthly. Missing holdings are never silently removed.')
    selected=st.multiselect('Portfolio holdings', UNIVERSE, default=['SPY','TLT'])
    if not selected:
        st.info('Select at least one holding.')
        return
    defaults=[60. if x=='SPY' else 40. for x in selected] if set(selected)=={'SPY','TLT'} else [100/len(selected)]*len(selected)
    weights=st.data_editor(pd.DataFrame({'Ticker':selected,'Weight (%)':defaults}), hide_index=True,
        disabled=['Ticker'], column_config={'Weight (%)':st.column_config.NumberColumn(min_value=0.,max_value=100.,step=1.)}, key='weights')
    w=weights.set_index('Ticker')['Weight (%)']/100
    sub=panel[(panel.index.year>=2006)&(panel.index.year<=2025)]
    try:
        p=portfolio_returns(sub,w.to_dict())
    except ValueError as e:
        st.error(str(e)); return
    evidence=screen(p.to_frame(), start=2006,end=2025)
    st.caption(f'Common observations: {p.index.min()}–{p.index.max()} · {len(p)} months · {int(evidence.Years.min())} complete years for monthly statistics · Gross of portfolio rebalance costs')
    if evidence.Years.min()<10:
        st.warning('The common history is short. These portfolio estimates are descriptive and particularly sensitive to individual years.')
    aligned=sub.loc[p.index,w[w>0].index]
    contribution=aligned.mul(w[w>0]).groupby(aligned.index.month).mean()
    contribution.index=[MONTHS[i-1] for i in contribution.index]
    # Show contributions for the identical observations, including partial listing years.
    st.plotly_chart(px.bar(contribution*100,barmode='relative', labels={'value':'Mean monthly contribution (pp)','index':'Month','variable':'Holding'}),width='stretch')
    st.caption('Contributions use all common months. The inference table below uses complete calendar years only, so a partial first year can change its mean.')
    st.dataframe(formatted(evidence[['Month','Years','Mean','MeanLow','MeanHigh','WinRate','Worst','Premium','HolmP']].assign(Month=MONTHS)),hide_index=True,width='stretch')
    st.info('Institutional use: prioritize exposure review, liquidity planning and scenario discussions. These are historical averages and losses, not forecasts or stress limits. Sector ETFs overlap with SPY and with one another.')
    csv_download(contribution, 'Download holding contributions', 'portfolio-calendar-contributions.csv')
    csv_download(p.to_frame(), 'Download portfolio returns', 'portfolio-monthly-returns.csv')


def validation_page():
    st.subheader('Validation against Yahoo Finance')
    v=compare_yahoo()
    st.markdown('Observed directly on Yahoo’s seasonality pages on November 30, 2026. The sample includes SPY, QQQ, TLT and AAPL, 2024–2025 monthly cells, Apple’s 2020 split year, and 2016–2026 average, median and win-rate summaries. November MTD and annual summaries are excluded from these checks.')
    summary=v.groupby(['Basis','Ticker']).agg(Checked=('Pass','size'),Matched=('Pass','sum')).reset_index()
    st.dataframe(summary,hide_index=True,width='stretch')
    st.success('Split-adjusted Close with monthly returns rounded to two percentage decimals before aggregation matches 240/240 sampled cells within display precision. Full-precision Close matches 238/240. This supports the price-return methodology; it does not prove Yahoo’s internal code.')
    st.markdown('Two full-precision discrepancies are December medians: SPY differs by 0.63 bp and TLT by 0.70 bp. Early rounding explains both. Dividend adjustment matches fewer cells because it includes distributions, especially important for TLT. Research calculations retain full precision and use adjusted prices.')
    st.caption('Tolerances fixed to displayed precision: 0.005 percentage point for returns and 0.5 percentage point for integer win rates. Yahoo’s 10Y spans current year minus ten through current year, inclusively. Our explorer uses completed daily closes for MTD and excludes it from inference.')
    chosen=st.selectbox('Validation method', ['price','price_rounded','adjusted'])
    st.dataframe(v[v.Basis.eq(chosen)],hide_index=True,width='stretch')
    csv_download(v, 'Download cell-level validation', 'yahoo-validation.csv')
    for ticker in ['SPY','QQQ','TLT','AAPL']:
        st.link_button(f'Yahoo {ticker} seasonality',f'https://finance.yahoo.com/quote/{ticker}/seasonality/')
