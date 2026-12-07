# Bond ETF price vs NAV: which one is wrong?

A one-page case study for Jane Street outreach. Daily closing price vs official NAV for
LQD, HYG, AGG and TLT, Jan 2, 2018 to Dec 4, 2026 (2,244 trading days per fund).

## Files
- `index.html`: the one-pager (self-contained, fonts embedded, hover tooltips on the chart)
- `Bond-ETF-NAV-gap-Matthew-Papas.pdf`: the same page as a one-page PDF
- `data/ishares_nav.csv`: daily NAV and shares outstanding, parsed from iShares fund data files
- `data/prices_yahoo_close.csv`: unadjusted daily closes from Yahoo Finance (auto_adjust=False)
- `data/merged.csv`, `data/results.json`, `data/lqd_2020_chart.csv`: outputs of `analyze.py`
- `code/`: `fetch_prices.py`, `parse_ishares_nav.py`, `analyze.py`, `make_page.py`, `page_template.html`, `fonts/`

## Reproduce
```
pip install pandas numpy yfinance
python code/fetch_prices.py               # prices (needs internet)
python code/parse_ishares_nav.py raw/     # raw/LQD.xls etc. from each fund page's "Data Download"
python code/analyze.py                    # every number on the page -> data/results.json
python code/make_page.py                  # -> index.html
```

## What it measures
1. Gap = close / NAV - 1 (bp).
2. NAV response: slope of daily NAV return on same-day, 1-day-lagged and 2-day-lagged price returns, 2020 vs other years.
3. Big gaps (|gap| >= 100 bp): average 5-day NAV move toward the price vs price move toward the NAV, and the gap left.
4. Bond-market holidays (Columbus Day, Veterans Day): mean |gap| and |NAV move|, 2018-23 vs 2024-26.
5. Lag-adjusted gap: gap_t = a + b*price_return_t + c*gap_{t-1}, fit on 2018-19, evaluated on Mar-Apr 2020.

## Caveats
Yahoo closes are last trades; iShares' official premium uses the closing bid/ask midpoint.
No intraday, TRACE, or creation-basket data. The lag model is a test of the idea, not a pricing model.
