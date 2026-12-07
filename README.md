# When a bond ETF trades at a discount, which price is wrong?

A small, fully reproducible study of the gap between bond ETF prices and their official net asset value (NAV), using nine years of public data for four large iShares funds.

**Matthew Papas** · Tufts University, Computer Science and Applied Math (class of 2029) · December 2026

- One-page summary: [`Bond-ETF-NAV-gap-Matthew-Papas.pdf`](Bond-ETF-NAV-gap-Matthew-Papas.pdf) (or open [`index.html`](index.html) in a browser for the interactive chart)
- Every number in the summary is produced by [`code/analyze.py`](code/analyze.py) and saved to [`data/results.json`](data/results.json)

---

## The short version

A bond ETF has two prices. The **ETF price** is set by trading on the stock exchange, every second. The **NAV** is the fund's own daily estimate of what its bonds are worth. Most corporate bonds trade rarely, so the NAV is built partly from dealer quotes and pricing models.

Every ETF publishes the daily gap between the two (its "premium" or "discount"). In March 2020, LQD, the largest investment-grade corporate bond ETF, showed a 5% discount and then a 5% premium four trading days later. That looks like the ETF was badly mispriced.

This project asks a simple question: **when the two disagree, which one moves to meet the other?**

For LQD, the answer was clear: the NAV moved to the price, and the price did not move back toward the NAV. The ETF price was the better estimate, and the official value was a few days late. The published gap mostly measured how stale the NAV was, not how wrong the ETF was.

---

## Data

| | Source | Fields | Coverage used |
|---|---|---|---|
| NAV | iShares fund data files ("Data Download" on each fund page, `Historical` sheet) | Daily NAV per share, shares outstanding | Jan 2, 2018 to Dec 4, 2026 |
| Price | Yahoo Finance via `yfinance`, `auto_adjust=False` | Unadjusted daily close | Jan 2, 2018 to Dec 4, 2026 |

After joining on date: **2,244 trading days per fund**, with no missing or filled values.

| Ticker | Fund | What it holds |
|---|---|---|
| LQD | iShares iBoxx $ Investment Grade Corporate Bond ETF | Investment-grade US corporate bonds |
| HYG | iShares iBoxx $ High Yield Corporate Bond ETF | High-yield ("junk") US corporate bonds |
| AGG | iShares Core US Aggregate Bond ETF | The broad US investment-grade bond market (Treasuries, mortgages, corporates) |
| TLT | iShares 20+ Year Treasury Bond ETF | Long-dated US Treasuries |

The gap is defined as `gap_bp = (close / NAV - 1) × 10,000`, in basis points (100 bp = 1%).

---

## Findings

### 1. The gap was huge in March 2020, and it flipped sign in four days

| | Largest discount | Largest premium |
|---|---|---|
| LQD | −508 bp (Mar 19, 2020) | +504 bp (Mar 25, 2020) |
| HYG | −166 bp (Oct 10, 2022) | +459 bp (Apr 9, 2020) |
| AGG | −443 bp (Mar 12, 2020) | +106 bp (Oct 9, 2023) |
| TLT | −498 bp (Mar 11, 2020) | +239 bp (Oct 9, 2023) |

The turning points line up with the Federal Reserve's announcements: on **March 23, 2020** it said it would buy investment-grade corporate bond ETFs, and on **April 9** it extended that to high yield. HYG's largest premium is on April 9. (Oct 10, 2022 and Oct 9, 2023 are both Columbus Day; see finding 4.)

Average daily absolute gap by year (bp):

| | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| LQD | 12.5 | 16.3 | **46.2** | 10.3 | 21.3 | 15.6 | 7.6 | 6.4 | 4.8 |
| HYG | 23.9 | 22.6 | **46.7** | 16.0 | 36.7 | 24.1 | 17.8 | 17.1 | 14.1 |
| AGG | 6.0 | 7.0 | **19.0** | 3.4 | 6.5 | 5.7 | 3.5 | 3.4 | 3.1 |
| TLT | 11.7 | 11.6 | **26.6** | 4.7 | 8.2 | 10.1 | 5.6 | 5.0 | 4.1 |

### 2. After a big gap, LQD's NAV did the catching up

For every day with a gap of at least 1%, I measured how far the NAV and the price each moved *toward each other* over the next five trading days.

| | Days with gap ≥ 1% | Average gap | NAV moved toward price | Price moved toward NAV | Gap left after 5 days |
|---|---|---|---|---|---|
| **LQD** | 23 | 238 bp | **+285 bp** | **−51 bp** | 3 bp |
| HYG | 34 | 158 bp | +47 bp | +98 bp | 12 bp |
| AGG | 10 | 222 bp | +67 bp | +98 bp | 59 bp |
| TLT | 13 | 230 bp | +153 bp | +14 bp | 65 bp |

For LQD the gap almost fully closed, and all of it came from the NAV. The price actually kept moving the other way. **This is not universal:** for HYG and AGG the price did more of the closing, which is why the summary states the finding for LQD only.

### 3. In 2020, LQD's NAV absorbed less than half of each day's price move

I regressed each fund's daily NAV return on the ETF's price return the same day, one day earlier and two days earlier. The same-day coefficient is the share of a price move that shows up in that day's NAV.

| | Same day, 2020 | +1 day, 2020 | +2 days, 2020 | Same day, other years |
|---|---|---|---|---|
| **LQD** | **45%** | 22% | 8% | 90% |
| HYG | 59% | 23% | 8% | 61% |
| AGG | 40% | 17% | −2% | 95% |
| TLT | 89% | 10% | 3% | 97% |

Treasuries (TLT) price almost instantly. Investment-grade corporates (LQD) are normally fresh but went stale in the 2020 selloff. High yield (HYG) is somewhat stale every year, which fits how rarely those bonds trade.

### 4. Bond-market holidays show the lag directly, and it looks already fixed

On Columbus Day and Veterans Day the stock market is open but the US bond market is closed. The ETF trades; the bonds mostly don't.

| | 2018–2023: avg NAV move | 2018–2023: avg gap | 2024–2026: avg gap | Normal-day avg gap |
|---|---|---|---|---|
| LQD | 2.5 bp | 54 bp | 19 bp | 16 bp |
| HYG | 3.9 bp | 65 bp | 31 bp | 24 bp |
| AGG | 1.9 bp | 27 bp | 5 bp | 6 bp |
| TLT | 1.8 bp | 67 bp | 10 bp | 10 bp |

Through 2023 the NAV barely moved on those days (roughly one day of interest), so the published gap was simply that day's ETF move. From 2024 the NAVs do move on those days and the holiday gaps fell close to normal. I can't see why from public data, but the easy case appears to have been addressed.

### 5. Arbitrage shows up in the share count

Authorized participants create new ETF shares when the ETF trades above its bonds. Between March 23 and April 30, 2020, LQD traded at a premium on 25 of 28 days and its shares outstanding rose from 262.7M to 357.8M: **about 95M new shares, roughly $12.3B at NAV**.

---

## The small idea: a lag-adjusted gap

The premium/discount history that every ETF has to publish treats a stale-NAV gap the same as a real mispricing. Showing a lag-adjusted gap next to it would make stress periods easier to read.

To test the idea, I fit a deliberately simple two-term model **only on 2018–2019 data**:

```
expected_gap_t = a + b × price_return_t + c × gap_(t−1)
```

- `price_return_t` captures the part of today's move the NAV hasn't absorbed yet.
- `gap_(t−1)` captures yesterday's gap that hasn't closed yet.
- The lag-adjusted gap is the actual gap minus the expected gap.

Fitted coefficients for LQD: `a = 5.40`, `b = 0.112`, `c = 0.456` (returns and gaps in bp).

Out of sample, on March–April 2020:

| | Raw average gap | Lag-adjusted average gap |
|---|---|---|
| LQD | 139 bp | **80 bp** |
| HYG | 106 bp | **52 bp** |
| AGG | 72 bp | 57 bp |
| TLT | 87 bp | 86 bp |

It removes roughly half of the corporate-bond gaps and almost none of TLT's. TLT's 2020 gaps are not a lag story, and the model leaves them alone.

Firms that make markets in these ETFs price them intraday with far better inputs. This is a public-data test of the mechanism, not a pricing model.

---

## Limitations

- **Closing price definition.** Yahoo's close is the last trade. iShares computes its official premium/discount from the closing bid/ask midpoint, so my gaps are noisier, especially on quiet days.
- **No intraday, bond-level or basket data.** I don't use intraday quotes, TRACE bond trades, creation/redemption basket contents or AP costs.
- **Simple models on purpose.** The regressions are plain OLS without reported standard errors, and the lag model has two terms. They test whether the effect is there and roughly how large it is, not how to trade it.
- **Holiday definition.** Bond-market holidays are approximated as Columbus Day (second Monday of October) and weekday November 11. Observed-day shifts in some years are not all captured.
- **Four funds, one issuer.** All four are iShares, so the NAV methodology is consistent, but results may differ for other issuers.

---

## Repository layout

```
.
├── README.md
├── index.html                          # one-page summary, self-contained (fonts embedded), interactive chart
├── Bond-ETF-NAV-gap-Matthew-Papas.pdf  # the same page as a one-page PDF
├── code/
│   ├── fetch_prices.py                 # Yahoo Finance closes -> data/prices_yahoo_close.csv
│   ├── parse_ishares_nav.py            # iShares .xls (SpreadsheetML) -> data/ishares_nav.csv
│   ├── analyze.py                      # every statistic -> data/results.json, data/merged.csv
│   ├── make_page.py                    # builds index.html from results.json + page_template.html
│   ├── page_template.html
│   └── fonts/                          # Source Serif 4, IBM Plex Mono (SIL Open Font License)
└── data/
    ├── ishares_nav.csv                 # date, ticker, nav, shares_out
    ├── prices_yahoo_close.csv          # date, LQD, HYG, AGG, TLT
    ├── merged.csv                      # joined daily panel with gap_bp
    ├── lqd_2020_chart.csv              # chart data (Feb 14 to Apr 30, 2020)
    └── results.json                    # all reported numbers
```

## Reproduce

Requires Python 3.9+.

```bash
pip install pandas numpy yfinance

# 1. Prices (needs internet access to Yahoo Finance)
python code/fetch_prices.py

# 2. NAVs: on each fund's ishares.com page, click "Data Download" and save the
#    files as raw/LQD.xls, raw/HYG.xls, raw/AGG.xls, raw/TLT.xls
#    (iShares does not serve these files to scripts, so this step is manual)
python code/parse_ishares_nav.py raw/

# 3. Analysis and page
python code/analyze.py      # prints and saves data/results.json
python code/make_page.py    # writes index.html
```

Steps 1 and 2 only refresh the data. The committed CSVs in `data/` let you run step 3 directly. The analysis stops at December 4, 2026, the last full close in the NAV files.

## Sources

- iShares fund pages and data files for LQD, HYG, AGG and TLT (ishares.com)
- Yahoo Finance daily price history, via the `yfinance` Python package
- Federal Reserve, Primary and Secondary Market Corporate Credit Facilities, announced March 23, 2020 and expanded April 9, 2020
