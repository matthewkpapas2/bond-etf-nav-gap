"""Every number on the one-pager comes from this script. Run from the folder above code/.
Inputs: data/ishares_nav.csv, data/prices_yahoo_close.csv. Output: data/merged.csv, data/results.json"""
import json, numpy as np, pandas as pd
END = "2026-12-04"            # last full close in the NAV files
TICKERS = ["LQD", "HYG", "AGG", "TLT"]

nav = pd.read_csv("data/ishares_nav.csv", parse_dates=["date"])
px = pd.read_csv("data/prices_yahoo_close.csv", parse_dates=["date"])
px = px[px.date <= END].melt("date", var_name="ticker", value_name="close")
d = px.merge(nav, on=["date", "ticker"]).sort_values(["ticker", "date"])
d["prem_bp"] = (d.close / d.nav - 1) * 1e4
d.to_csv("data/merged.csv", index=False)

def bond_holiday(x):
    """US bond market (SIFMA) closed while NYSE open: Columbus Day, Veterans Day (weekday)."""
    return (x.month == 10 and x.weekday() == 0 and 8 <= x.day <= 14) or \
           (x.month == 11 and x.day == 11 and x.weekday() < 5)

def ols(y, *xs):
    X = np.column_stack([np.ones(len(y)), *xs])
    return np.linalg.lstsq(X, y, rcond=None)[0]

R = {"window": [str(d.date.min().date()), END], "days_per_fund": int(d.groupby("ticker").size().iloc[0]), "funds": {}}
for t in TICKERS:
    g = d[d.ticker == t].set_index("date").copy()
    g["nav_ret"] = np.log(g.nav / g.nav.shift(1)) * 1e4
    g["px_ret"] = np.log(g.close / g.close.shift(1)) * 1e4
    f = {}
    f["mean_abs_prem_by_year"] = g.prem_bp.abs().groupby(g.index.year).mean().round(1).to_dict()
    f["min_prem"] = [str(g.prem_bp.idxmin().date()), round(g.prem_bp.min())]
    f["max_prem"] = [str(g.prem_bp.idxmax().date()), round(g.prem_bp.max())]

    # 1) How much of a day's ETF price move shows up in that day's NAV (and the next two days)?
    h = g.assign(r1=g.px_ret.shift(1), r2=g.px_ret.shift(2)).dropna(subset=["nav_ret", "px_ret", "r1", "r2"])
    for lab, m in [("2020", h.index.year == 2020), ("other_years", h.index.year != 2020)]:
        b = ols(h.nav_ret[m], h.px_ret[m], h.r1[m], h.r2[m])
        f[f"nav_response_{lab}"] = [round(v, 2) for v in b[1:]]  # same day, +1 day, +2 days

    # 2) Big gaps (>=1%): over the next 5 days, does NAV move to the price or price to the NAV?
    k = 5
    nav_f = np.log(g.nav.shift(-k) / g.nav) * 1e4
    px_f = np.log(g.close.shift(-k) / g.close) * 1e4
    big = g.index[(g.prem_bp.abs() >= 100) & nav_f.notna()]
    s = np.sign(g.prem_bp[big])
    f["big_gap_days"] = len(big)
    f["big_gap_avg_bp"] = round(float((g.prem_bp[big] * s).mean()))
    f["big_gap_5d_nav_toward_bp"] = round(float((nav_f[big] * s).mean()))
    f["big_gap_5d_px_toward_bp"] = round(float((-px_f[big] * s).mean()))
    f["big_gap_left_after_5d_bp"] = round(float((g.prem_bp.shift(-k)[big] * s).mean()))

    # 3) Bond-market holidays
    hol = [x for x in g.index if bond_holiday(x)]
    for lab, yrs in [("2018_2023", range(2018, 2024)), ("2024_2026", range(2024, 2027))]:
        hh = [x for x in hol if x.year in yrs]
        f[f"holiday_mean_abs_prem_{lab}"] = round(float(g.prem_bp[hh].abs().mean()))
        f[f"holiday_mean_abs_navret_{lab}"] = round(float(g.nav_ret[hh].abs().mean()), 1)
    f["normal_day_mean_abs_prem"] = round(float(g.prem_bp[[x for x in g.index if not bond_holiday(x)]].abs().mean()), 1)

    # 4) Lag-adjusted gap: fit on 2018-2019 only, test on Mar-Apr 2020 (out of sample)
    m = g.assign(p1=g.prem_bp.shift(1)).dropna(subset=["px_ret", "p1"])
    tr = m.index < "2020-01-01"
    te = (m.index >= "2020-03-01") & (m.index < "2020-05-01")
    b = ols(m.prem_bp[tr], m.px_ret[tr], m.p1[tr])
    resid = m.prem_bp - (b[0] + b[1] * m.px_ret + b[2] * m.p1)
    f["lag_model_coefs"] = [round(v, 3) for v in b]
    f["mar_apr_2020_mean_abs_raw"] = round(float(m.prem_bp[te].abs().mean()))
    f["mar_apr_2020_mean_abs_adjusted"] = round(float(resid[te].abs().mean()))
    g["adj_bp"] = resid

    # 5) Creations: shares outstanding around the Fed's Mar 23, 2020 announcement
    f["shares_out_2020"] = {dt: int(g.shares_out[dt]) for dt in ["2020-03-02", "2020-03-23", "2020-04-30"]}
    f["nav_2020-04-30"] = round(float(g.nav["2020-04-30"]), 2)
    R["funds"][t] = f
    if t == "LQD":
        g.loc["2020-02-14":"2020-04-30", ["close", "nav", "prem_bp", "adj_bp"]].round(3).to_csv("data/lqd_2020_chart.csv")

json.dump(R, open("data/results.json", "w"), indent=1)
print(json.dumps(R, indent=1))
